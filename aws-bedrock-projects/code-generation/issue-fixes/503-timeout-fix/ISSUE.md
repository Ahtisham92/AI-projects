# Issue Fix: 503 Service Unavailable — API Gateway Timeout

## The Problem

After the Lambda function was connected to API Gateway and tested with Postman, every request returned:

```
503 Service Unavailable
Response time: 30.96 seconds
```

---

## Root Cause

API Gateway has a **hard limit of 29 seconds** for a Lambda response. If Lambda doesn't respond within 29 seconds, API Gateway kills the connection and returns a `503 Service Unavailable` to the client — no matter how long Lambda continues running.

Amazon Bedrock (Claude) takes anywhere from **30 to 60 seconds** to generate code for a typical prompt.

So the flow was:

```
Client → API Gateway → Lambda → Bedrock (30-60s) ← Lambda times out here
                                                     API Gateway returns 503
```

The Lambda itself was working correctly — Bedrock was generating the code and S3 saves were succeeding. But the client never saw the success response because API Gateway had already given up.

---

## Evidence

### 503 error in Postman
- Response: `503 Service Unavailable`
- Response time: `30.96 seconds` (just over API Gateway's 29s hard limit)

### CloudWatch logs showing success AFTER the 503
The Lambda kept running and completed the job even after API Gateway returned 503. This confirmed the issue was **not** a code bug — it was an architectural mismatch between API Gateway's timeout and Bedrock's response time.

---

## What I Tried First (Didn't Work)

**Increasing Lambda timeout** — Lambda timeout can be set up to 15 minutes. But this doesn't help because API Gateway's 29-second limit is on the *API Gateway side*, not the Lambda side. Lambda can run longer, but API Gateway won't wait.

---

## The Fix: Async Lambda Self-Invocation

Instead of waiting for Bedrock to finish before responding to API Gateway, the Lambda now:

1. **Receives the request** from API Gateway
2. **Validates all inputs** (same validation as before)
3. **Fires itself again** as a background job (`InvocationType='Event'`)
4. **Returns 200 immediately** to API Gateway (within 2-3 seconds)
5. **Background Lambda** does the actual Bedrock call and S3 save (takes 50+ seconds — no problem, nobody is waiting)

```
Client → API Gateway → Lambda (validates, fires async) → returns 200 in ~2s
                                        ↓
                              Background Lambda
                                        ↓
                                   Bedrock (50s)
                                        ↓
                                      S3 save
```

The key parameter is `InvocationType='Event'` — this means "fire and forget". Lambda doesn't wait for the background invocation to complete.

---

## Code Changes

**Only `lambda_function.py` was changed.** All other files (`validators.py`, `bedrock_service.py`, `s3_service.py`, `response_helper.py`) remained exactly the same.

### Before (original_lambda_function.py)

```python
def lambda_handler(event, context):
    # ... validate input ...

    # Blocks here for 30-60 seconds → 503
    generated_code = generate_code_using_bedrock(message, language)
    save_code_to_s3(generated_code, S3_BUCKET, s3_key)

    return success_response(message="Code generation completed!", data={"s3_key": s3_key})
```

### After (fixed_lambda_function.py)

```python
def lambda_handler(event, context):

    # Background execution — runs when Lambda re-invokes itself
    if event.get("_async"):
        generated_code = generate_code_using_bedrock(...)
        save_code_to_s3(...)
        return {"statusCode": 200}

    # First call from API Gateway — validate, fire async, return immediately
    # ... validate input ...

    lambda_client.invoke(
        FunctionName=context.function_name,
        InvocationType="Event",           # fire and forget
        Payload=json.dumps({"_async": True, ...})
    )

    return success_response(message="Code generation started! Check S3 for output shortly.")
```

---

## Additional AWS Change Required

### IAM Policy — Lambda Self-Invocation Permission

The Lambda execution role needed a new inline policy to allow it to invoke itself:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": "lambda:InvokeFunction",
      "Resource": "arn:aws:lambda:eu-north-1:552800114939:function:bedrock-code-generation"
    }
  ]
}
```

Without this policy, the `lambda_client.invoke()` call would fail with an `AccessDeniedException`.

### Lambda Timeout — Set to 5 Minutes

The background Lambda (the async re-invocation) needs enough time to call Bedrock and save to S3. The default Lambda timeout is 3 seconds — far too short. It was increased to **5 minutes (300 seconds)** in the Lambda Configuration → General configuration settings.

---

## Result After Fix

| | Before | After |
|---|---|---|
| API response | `503 Service Unavailable` | `200 OK` |
| Response time | 30.96 seconds | **2.99 seconds** |
| Code generated | Yes (but client never knew) | Yes (saved to S3 in background) |

### CloudWatch proof
```
START RequestId: 4d196cab  ← API Gateway call
END RequestId: 4d196cab    Duration: 2020ms   ← returns 200 in 2 seconds
START RequestId: 601cea78  ← background async Lambda
Code saved to s3://bedrock-codegen-bucket-.../opportunity_20261130_203746.py
END RequestId: 601cea78    Duration: 52660ms  ← Bedrock + S3 took 52 seconds
```

---

## What I Learned

- API Gateway has a **hard 29-second timeout** that cannot be changed
- Lambda timeout and API Gateway timeout are **independent limits**
- The solution for long-running Lambda tasks behind API Gateway is **async self-invocation**
- `InvocationType='Event'` = fire and forget (async)
- `InvocationType='RequestResponse'` = wait for result (sync, the default)
- IAM permissions must explicitly allow `lambda:InvokeFunction` even for self-invocation
- Always check CloudWatch logs before concluding the code is broken — sometimes the code works but the architecture doesn't

---

## Files in This Folder

| File | Description |
|------|-------------|
| `original_lambda_function.py` | The original synchronous version that caused 503 |
| `fixed_lambda_function.py` | The async self-invocation fix |
| `ISSUE.md` | This document |
