
import boto3
import csv
import json
import os
from urllib.parse import unquote_plus
from io import StringIO

s3 = boto3.client("s3")
sqs = boto3.client("sqs")

QUEUE_URL = os.environ["QUEUE_URL"]


def lambda_handler(event, context):

    for record in event["Records"]:

        bucket_name = record["s3"]["bucket"]["name"]
        file_name = unquote_plus(
            record["s3"]["object"]["key"]
        )

        # Read CSV file from S3
        response = s3.get_object(
            Bucket=bucket_name,
            Key=file_name
        )

        csv_content = response["Body"].read().decode("utf-8")

        csv_reader = csv.DictReader(
            StringIO(csv_content)
        )

        total_records = sum(1 for row in csv_reader)

        # Prepare message for SQS
        message = {
            "bucket": bucket_name,
            "file_name": file_name,
            "total_records": total_records,
            "status": "CSV processing completed"
        }

        # Send message to SQS
        sqs.send_message(
            QueueUrl=QUEUE_URL,
            MessageBody=json.dumps(message)
        )

        print("CSV processed:", file_name)
        print("Total records:", total_records)
        print("Message sent to SQS")

    return {
        "statusCode": 200,
        "body": "CSV processing information sent to SQS"
    }
