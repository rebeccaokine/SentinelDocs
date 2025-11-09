import json, os, uuid, boto3, mimetypes, urllib.parse

s3 = boto3.client("s3")
BUCKET_NAME = os.environ["BUCKET_NAME"]

# Allowed MIME types for upload
ALLOWED_MIME = {
    "application/pdf",
    "image/png",
    "image/jpeg",
    "application/msword",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
}

def lambda_handler(event, context):
    try:
        qs = (event.get("queryStringParameters") or {})
        filename = qs.get("filename", "")
        content_type = qs.get("content_type") or mimetypes.guess_type(filename)[0] or "application/octet-stream"

        if content_type not in ALLOWED_MIME:
            return _resp(400, {"error": f"unsupported content type: {content_type}"})

        # Generate unique file ID and key
        ext = ""
        if "." in filename:
            ext = filename[filename.rfind("."):]
        file_id = str(uuid.uuid4())
        key = f"{file_id}{ext}"

        presigned_url = s3.generate_presigned_url(
            "put_object",
            Params={
                "Bucket": BUCKET_NAME,
                "Key": key,
                "ContentType": content_type,
            },
            ExpiresIn=600,
        )

        return _resp(200, {"upload_url": presigned_url, "file_id": file_id, "key": key, "content_type": content_type})
    except Exception as e:
        return _resp(500, {"error": str(e)})

def _resp(code, body):
    return {
        "statusCode": code,
        "headers": {
            "Access-Control-Allow-Origin": "*",
            "Access-Control-Allow-Headers": "Content-Type",
            "Access-Control-Allow-Methods": "GET,OPTIONS"
        },
        "body": json.dumps(body)
    }
