import json
import boto3
from datetime import datetime

from validators import validate_language, validate_message, validate_filename, LANGUAGE_EXTENSIONS
from bedrock_service import generate_code_using_bedrock
from s3_service import save_code_to_s3
from response_helper import error_response, success_response

S3_BUCKET = "bedrock-codegen-bucket-ahti-552800114939-eu-north-1-an"


def lambda_handler(event, context):

    # ── BACKGROUND EXECUTION ─────────────────────────────────────────
    # This block runs when Lambda re-invokes itself asynchronously.
    # API Gateway never sees this — it already got its 200 response.
    if event.get("_async"):
        try:
            message = event["message"]
            language = event["language"]
            file_name = event["file_name"]

            generated_code = generate_code_using_bedrock(message, language)

            extension = LANGUAGE_EXTENSIONS.get(language.lower(), "txt")
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            s3_key = f"code_output/{file_name}_{timestamp}.{extension}"

            save_code_to_s3(generated_code, S3_BUCKET, s3_key)
            print(f"Background job completed: {s3_key}")

        except Exception as e:
            print(f"Background execution error: {e}")

        return {"statusCode": 200}

    # ── FIRST CALL FROM API GATEWAY ──────────────────────────────────
    # Validates input, fires async Lambda, returns 200 immediately.
    # Solves API Gateway's 29-second timeout for long-running prompts.
    try:
        body = json.loads(event["body"])

        # Check required fields exist
        missing_keys = [k for k in ["key", "message", "file_name"] if k not in body]
        if missing_keys:
            return error_response(400, "MISSING_FIELDS", f"Missing required fields: {', '.join(missing_keys)}")

        # Check fields are not empty
        empty_keys = [k for k in ["key", "message", "file_name"] if not str(body[k]).strip()]
        if empty_keys:
            return error_response(400, "EMPTY_FIELDS", f"Fields cannot be empty: {', '.join(empty_keys)}")

        language = body["key"].strip()
        message = body["message"].strip()
        file_name = body["file_name"].strip()

        # Validate language
        is_valid, err = validate_language(language)
        if not is_valid:
            return error_response(400, "INVALID_LANGUAGE", err)

        # Validate message
        is_valid, err = validate_message(message)
        if not is_valid:
            return error_response(400, "INVALID_MESSAGE", err)

        # Validate file name
        is_valid, err = validate_filename(file_name)
        if not is_valid:
            return error_response(400, "INVALID_FILENAME", err)

        # Fire this same Lambda asynchronously — no waiting
        lambda_client = boto3.client("lambda", region_name="eu-north-1")
        lambda_client.invoke(
            FunctionName=context.function_name,
            InvocationType="Event",
            Payload=json.dumps({
                "_async": True,
                "message": message,
                "language": language,
                "file_name": file_name
            })
        )

        return success_response(
            message="Code generation started! Check S3 for output shortly.",
            data={"file_name": file_name}
        )

    except Exception as e:
        print(f"lambda_handler error: {e}")
        return error_response(500, "INTERNAL_ERROR", str(e))
