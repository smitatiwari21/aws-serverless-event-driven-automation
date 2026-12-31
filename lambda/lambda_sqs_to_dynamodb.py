
import boto3
import json
import os

dynamodb = boto3.resource("dynamodb")
sns = boto3.client("sns")

TABLE_NAME = os.environ["TABLE_NAME"]
SNS_TOPIC_ARN = os.environ["SNS_TOPIC_ARN"]

table = dynamodb.Table(TABLE_NAME)


def lambda_handler(event, context):

    for record in event["Records"]:

        # Read message from SQS
        message = json.loads(record["body"])

        bucket_name = message["bucket"]
        file_name = message["file_name"]
        total_records = message["total_records"]
        status = message["status"]

        # Prepare DynamoDB item
        item = {
            "RecordID": file_name,
            "bucket": bucket_name,
            "total_records": total_records,
            "status": status
        }

        # Store information in DynamoDB
        table.put_item(Item=item)

        print("Record stored in DynamoDB:", item)

        # Send SNS notification
        sns.publish(
            TopicArn=SNS_TOPIC_ARN,
            Subject="CSV Processing Completed",
            Message=json.dumps(item)
        )

        print("SNS notification published successfully")

    return {
        "statusCode": 200,
        "body": "Messages processed successfully"
    }
