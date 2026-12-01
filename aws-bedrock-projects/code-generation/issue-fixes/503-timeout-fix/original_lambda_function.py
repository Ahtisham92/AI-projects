import json
import boto3
from datetime import datetime

from validators import validate_language, validate_message, validate_filename, LANGUAGE_EXTENSIONS
from bedrock_service import generate_code_using_bedrock
from s3_service import save_code_to_s3
from response_helper import error_response, success_response

S3_BUCKET = "bedrock-codegen-bucket-ahti-552800114939-eu-north-1-an"


def lambda_handler(event, context):
    try:
        body = json.loads(event["body"])

        missing_keys = [k for k in ["key", "message", "file_name"] if k not in body]
        if missing_keys:
            return error_response(400, "MISSING_FIELDS", f"Missing required fields: {', '.join(missing_keys)}")

        empty_keys = [k for k in ["key", "message", "file_name"] if not str(body[k]).strip()]
        if empty_keys:
            return error_response(400, "EMPTY_FIELDS", f"Fields cannot be empty: {', '.join(empty_keys)}")

        language = body["key"].strip()
        message = body["message"].strip()
        file_name = body["file_name"].strip()

        is_valid, err = validate_language(language)
        if not is_valid:
            return error_response(400, "INVALID_LANGUAGE", err)

        is_valid, err = validate_message(message)
        if not is_valid:
            return error_response(400, "INVALID_MESSAGE", err)

        is_valid, err = validate_filename(file_name)
        if not is_valid:
            return error_response(400, "INVALID_FILENAME", err)

        # Calls Bedrock synchronously — blocks here for 30-60 seconds
        # This causes API Gateway to return 503 Service Unavailable
        # because API Gateway has a hard 29-second timeout
        generated_code = generate_code_using_bedrock(message, language)

        extension = LANGUAGE_EXTENSIONS.get(language.lower(), "txt")
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        s3_key = f"code_output/{file_name}_{timestamp}.{extension}"

        save_code_to_s3(generated_code, S3_BUCKET, s3_key)

        return success_response(
            message="Code generation completed!",
            data={"s3_key": s3_key}
        )

    except Exception as e:
        print(f"lambda_handler error: {e}")
        return error_response(500, "INTERNAL_ERROR", str(e))
