import json
import boto3
import botocore.config


def generate_code_using_bedrock(message: str, language: str) -> str:
    body = {
        "anthropic_version": "bedrock-2023-05-31",
        "max_tokens": 2048,
        "temperature": 0.1,
        "messages": [
            {
                "role": "user",
                "content": f"Write {language} code for the following instructions: {message}"
            }
        ]
    }

    try:
        bedrock = boto3.client(
            "bedrock-runtime",
            region_name="eu-north-1",
            config=botocore.config.Config(
                read_timeout=300,
                retries={"max_attempts": 3}
            )
        )
        response = bedrock.invoke_model(
            body=json.dumps(body),
            modelId="eu.anthropic.claude-sonnet-4-6"
        )
        response_content = response.get("body").read().decode("utf-8")
        response_data = json.loads(response_content)
        return response_data["content"][0]["text"].strip()

    except Exception as e:
        print(f"Error generating code: {e}")
        raise e
