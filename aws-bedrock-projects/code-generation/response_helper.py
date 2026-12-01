import json


def error_response(status_code: int, error_code: str, message: str) -> dict:
    return {
        "statusCode": status_code,
        "headers": {"Content-Type": "application/json"},
        "body": json.dumps({
            "status": "error",
            "error_code": error_code,
            "message": message
        })
    }


def success_response(message: str, data: dict = None) -> dict:
    body = {
        "status": "success",
        "message": message
    }
    if data:
        body["data"] = data
    return {
        "statusCode": 200,
        "headers": {"Content-Type": "application/json"},
        "body": json.dumps(body)
    }
