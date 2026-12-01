# AI Code Generator — AWS Bedrock + Claude

A fully serverless REST API that generates production-ready code in 21 programming languages using Amazon Bedrock (Claude). Send a plain-English instruction via API — get back working code, automatically saved to S3.

---

## Live Demo

**Endpoint:**
```
POST https://{api-id}.execute-api.eu-north-1.amazonaws.com/dev/code-generation
```

**Request:**
```json
{
  "key": "python",
  "message": "Implement a binary search algorithm",
  "file_name": "binary_search"
}
```

**Success Response:**
```json
{
  "status": "success",
  "message": "Code generation completed!",
  "data": {
    "s3_key": "code_output/binary_search_20261201_143022.py"
  }
}
```

**Error Response:**
```json
{
  "status": "error",
  "error_code": "INVALID_LANGUAGE",
  "message": "Invalid language 'brainfuck'. Supported languages: bash, c, c#..."
}
```

---

## Architecture

![AWS Architecture Diagram](architecture_diagram.svg)

<details>
<summary>Text version</summary>

```
┌─────────────┐
│   Client    │  POST /code-generation
│  (Postman)  │  {"key": "python", "message": "...", "file_name": "..."}
└──────┬──────┘
       │
       ▼
┌─────────────────────┐
│    API Gateway      │  REST API — eu-north-1
│  (REST API)         │  Resource: /code-generation
│                     │  Method: POST
└──────┬──────────────┘
       │  Proxy Integration
       ▼
┌─────────────────────┐
│    AWS Lambda       │  Python 3.11 — eu-north-1
│                     │  ├── Input validation
│  lambda_function.py │  ├── Language check
│  validators.py      │  ├── Message check
│  bedrock_service.py │  ├── Calls Bedrock
│  s3_service.py      │  └── Saves to S3
│  response_helper.py │
└──────┬──────────────┘
       │
       ├─────────────────────────────────┐
       ▼                                 ▼
┌─────────────────┐           ┌─────────────────────┐
│ Amazon Bedrock  │           │      Amazon S3      │
│                 │           │                     │
│ Claude Sonnet   │           │ bedrock-codegen-     │
│ 4.6 (eu-north-1)│           │ bucket-ahti-.../    │
│                 │           │ code_output/        │
│ Generates code  │           │ {filename}.{ext}    │
└─────────────────┘           └─────────────────────┘
```

</details>

---

## AWS Services Used

| Service | Role | Configuration |
|---------|------|---------------|
| **API Gateway** | Exposes REST endpoint to internet | REST API, POST method, Lambda proxy integration, `dev` stage |
| **AWS Lambda** | Runs application logic | Python 3.11, 256MB memory, 60s timeout |
| **Amazon Bedrock** | Hosts Claude AI model | `eu.anthropic.claude-sonnet-4-6`, eu-north-1 |
| **Amazon S3** | Stores generated code files | Bucket: `bedrock-codegen-bucket-ahti-*` |
| **IAM Role** | Grants Lambda permission to access S3 and Bedrock | Custom policy with `bedrock:InvokeModel` + `s3:PutObject` |
| **CloudWatch** | Logs and monitoring | Auto-created log group `/aws/lambda/code-generator` |

---

## How I Built It — Step by Step

### Step 1 — Created S3 Bucket
- Created bucket: `bedrock-codegen-bucket-ahti-552800114939-eu-north-1-an`
- Region: `eu-north-1`
- Purpose: Store all AI-generated code files

### Step 2 — Set Up Amazon Bedrock
- Enabled Claude Sonnet 4.6 in `eu-north-1`
- Model ID used: `eu.anthropic.claude-sonnet-4-6`
- Uses the **Messages API** format (`anthropic_version: bedrock-2023-05-31`)

### Step 3 — Created Lambda Function
- Runtime: Python 3.11
- Wrote code in a **multi-file structure** (not one big file):
  - `lambda_function.py` — handler and orchestration only
  - `validators.py` — input validation logic
  - `bedrock_service.py` — Bedrock API integration
  - `s3_service.py` — S3 file storage
  - `response_helper.py` — consistent JSON response format
- Deployed by uploading all files as a single `.zip`

### Step 4 — Created IAM Role for Lambda
Created a custom IAM policy and attached it to the Lambda execution role:
```json
{
  "Effect": "Allow",
  "Action": [
    "bedrock:InvokeModel",
    "s3:PutObject",
    "logs:CreateLogGroup",
    "logs:CreateLogStream",
    "logs:PutLogEvents"
  ],
  "Resource": "*"
}
```
Without this, Lambda cannot call Bedrock or write to S3.

### Step 5 — Created API Gateway
- Type: REST API
- Created resource: `/code-generation`
- Created method: `POST`
- Integration: Lambda Proxy (passes full request to Lambda)
- Deployed to stage: `dev`
- This generated the public HTTPS endpoint

### Step 6 — Connected API Gateway → Lambda → S3
- API Gateway triggers Lambda on every POST request
- Lambda calls Bedrock to generate code
- Lambda saves the generated code file to S3
- Lambda returns structured JSON response to API Gateway
- API Gateway returns the response to the client

### Step 7 — Tested with Postman
- Sent POST request with `key`, `message`, `file_name`
- Verified 200 response and file appeared in S3
- Tested all validation error cases (400 responses)

---

## Project Structure

```
code-generation/
├── lambda_function.py              ← Handler only — orchestrates the flow
├── validators.py                   ← Language whitelist + message validation
├── bedrock_service.py              ← Amazon Bedrock / Claude integration
├── s3_service.py                   ← S3 file storage
├── response_helper.py              ← Consistent JSON response formatting
├── README.md                       ← This file
└── screenshots/
    ├── 01_lambda_function_trigger.webp     ← Lambda + API Gateway trigger configured
    ├── 02_cloudwatch_log_groups.webp       ← CloudWatch log group (30 invocations)
    ├── 03_cloudwatch_log_events_success.webp ← Successful async execution logs
    └── 04_s3_bucket_output.webp            ← S3 bucket with 10 generated code files
```

---

## Features

- **21 programming languages** supported
- **Input validation** — language whitelist, message content check, filename rules
- **Content moderation** — detects and blocks inappropriate language
- **Consistent JSON responses** — all success and error responses follow the same structure with `status`, `error_code`, `message`
- **Smart file naming** — user provides filename, correct extension added automatically per language
- **Secure** — no hardcoded credentials, IAM roles only
- **Fully serverless** — no servers to manage, auto-scales

---

## Supported Languages + File Extensions

| Language | Extension | Language | Extension |
|----------|-----------|----------|-----------|
| Python | `.py` | JavaScript | `.js` |
| TypeScript | `.ts` | Java | `.java` |
| C | `.c` | C++ | `.cpp` |
| C# | `.cs` | Go | `.go` |
| Rust | `.rs` | Ruby | `.rb` |
| PHP | `.php` | Swift | `.swift` |
| Kotlin | `.kt` | Scala | `.scala` |
| SQL | `.sql` | Bash | `.sh` |
| Shell | `.sh` | HTML | `.html` |
| CSS | `.css` | R | `.r` |
| MATLAB | `.m` | | |

---

## API Error Reference

| Status | error_code | Cause |
|--------|------------|-------|
| 400 | `MISSING_FIELDS` | `key`, `message` or `file_name` not sent |
| 400 | `EMPTY_FIELDS` | Any field sent as blank |
| 400 | `INVALID_LANGUAGE` | Language not in supported list |
| 400 | `INVALID_MESSAGE` | Too short, too long, bad words, invalid characters |
| 400 | `INVALID_FILENAME` | Special characters, spaces, too long |
| 500 | `NO_CODE_GENERATED` | Model returned empty response |
| 500 | `INTERNAL_ERROR` | Bedrock or S3 failure — check CloudWatch |

---

## Evidence — AWS Console Screenshots

### Lambda Function — API Gateway Trigger Connected
![Lambda function with API Gateway trigger](screenshots/01_lambda_function_trigger.webp)

### CloudWatch — 30 Invocations Logged
![CloudWatch log group showing 30 log streams](screenshots/02_cloudwatch_log_groups.webp)

### CloudWatch — Successful Async Execution
![CloudWatch log events showing async pattern working — first call returns in 2s, background call saves to S3 in 52s](screenshots/03_cloudwatch_log_events_success.webp)

> The log shows two Lambda executions: the first (RequestId `4d196cab`) completes in **2020ms** — that's the API Gateway call returning 200 immediately. The second (RequestId `601cea78`) runs for **52660ms** in the background, calling Bedrock and saving the file.

### S3 Bucket — 10 Generated Code Files
![S3 bucket code_output folder with 10 Python files generated by Claude](screenshots/04_s3_bucket_output.webp)

### Postman — 400 Validation Error (Invalid Filename)
![Postman showing 400 INVALID_FILENAME error when file_name contains a space](screenshots/05_postman_400_invalid_filename.webp)

> `"file_name": "binary search"` → rejected with `INVALID_FILENAME`. Spaces not allowed — only letters, numbers, underscores and hyphens.

### Postman — 200 Success Response
![Postman showing 200 OK with s3_key in response after valid request](screenshots/06_postman_200_success.webp)

> `"file_name": "binary_search"` → `200 OK` in 3.40s. Response confirms the S3 key: `code_output/binary_search_20261130_210710.py`

---

## What I Learned

- Serverless architecture design with AWS Lambda and API Gateway
- Amazon Bedrock integration using the Messages API format
- IAM roles and least-privilege permission model
- Multi-file Lambda code structure (professional pattern)
- Input validation and content moderation in APIs
- S3 file storage from Lambda
- Structured API error handling with meaningful error codes
- CloudWatch log debugging
- Regional model availability in Amazon Bedrock

---

## Author

**Ahtisham Ulhaq** — QA Engineer → AI Engineer

[![LinkedIn](https://img.shields.io/badge/LinkedIn-Connect-0077B5?style=flat&logo=linkedin)](https://linkedin.com/in/YOUR_PROFILE)
[![GitHub](https://img.shields.io/badge/GitHub-Follow-181717?style=flat&logo=github)](https://github.com/YOUR_USERNAME)
