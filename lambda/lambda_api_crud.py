
import boto3
import json
import os
from decimal import Decimal

dynamodb = boto3.resource("dynamodb")

TABLE_NAME = os.environ["TABLE_NAME"]
table = dynamodb.Table(TABLE_NAME)


def response(status_code, body):
    return {
        "statusCode": status_code,
        "headers": {
            "Content-Type": "application/json",
            "Access-Control-Allow-Origin": "*"
        },
        "body": json.dumps(
            body,
            default=lambda x: (
                int(x) if x % 1 == 0 else float(x)
            ) if isinstance(x, Decimal) else str(x)
        )
    }


def lambda_handler(event, context):

    try:
        method = event.get("httpMethod") or (
            event.get("requestContext", {})
            .get("http", {})
            .get("method")
        )

        path_parameters = event.get("pathParameters") or {}
        record_id = path_parameters.get("recordId")

        body = event.get("body")

        data = (
            json.loads(body, parse_float=Decimal)
            if body else {}
        )

        # CREATE - POST
        if method == "POST":

            if not data.get("RecordID"):
                return response(400, {
                    "message": "RecordID is required"
                })

            table.put_item(Item=data)

            return response(201, {
                "message": "Record created successfully"
            })

        # READ - GET
        elif method == "GET":

            if record_id:

                result = table.get_item(
                    Key={"RecordID": record_id}
                )

                item = result.get("Item")

                if not item:
                    return response(404, {
                        "message": "Record not found"
                    })

                return response(200, item)

            result = table.scan()

            return response(200, result.get("Items", []))

        # UPDATE - PUT
        elif method == "PUT":

            if not record_id:
                return response(400, {
                    "message": "RecordID is required"
                })

            existing = table.get_item(
                Key={"RecordID": record_id}
            ).get("Item")

            if not existing:
                return response(404, {
                    "message": "Record not found"
                })

            data.pop("RecordID", None)
            existing.update(data)

            table.put_item(Item=existing)

            return response(200, {
                "message": "Record updated successfully"
            })

        # DELETE - DELETE
        elif method == "DELETE":

            if not record_id:
                return response(400, {
                    "message": "RecordID is required"
                })

            result = table.delete_item(
                Key={"RecordID": record_id},
                ReturnValues="ALL_OLD"
            )

            if "Attributes" not in result:
                return response(404, {
                    "message": "Record not found"
                })

            return response(200, {
                "message": "Record deleted successfully"
            })

        else:
            return response(400, {
                "message": "Method not allowed"
            })

    except Exception as error:

        print("Error:", str(error))

        return response(500, {
            "message": "Internal server error"
        })
