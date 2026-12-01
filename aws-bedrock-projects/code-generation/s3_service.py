import boto3


def save_code_to_s3(code: str, s3_bucket: str, s3_key: str) -> None:
    s3 = boto3.client("s3")
    try:
        s3.put_object(Bucket=s3_bucket, Key=s3_key, Body=code)
        print(f"Code saved to s3://{s3_bucket}/{s3_key}")
    except Exception as e:
        print(f"Error saving code to S3: {e}")
        raise e
