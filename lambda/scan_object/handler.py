import json
import os
import boto3
from urllib.parse import unquote_plus

ddb = boto3.resource("dynamodb")
TABLE_NAME = os.environ["TABLE_NAME"]
table = ddb.Table(TABLE_NAME)

def lambda_handler(event, context):
    for record in event["Records"]:
        file_name = unquote_plus(record["s3"]["object"]["key"])
        event_time = record["eventTime"]

        table.put_item(Item={
            "file_id": file_name,
            "uploaded_at": event_time,
            "scan_status": "clean"
        })

    return {"statusCode": 200}
