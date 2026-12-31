# AWS Automation, Serverless & Event-Driven Application

An end-to-end, event-driven serverless cloud application built on AWS (`ap-south-1`) that automates CSV file processing, asynchronous message queueing, DynamoDB storage, email notifications, RESTful CRUD operations, and scheduled EC2 maintenance.

## Architecture Overview
- **Data Ingestion & Event Trigger:** Amazon S3 (`aws-automation-2026`) triggers `Lambda-S3-to-SQS` automatically whenever a `.csv` file is uploaded.
- **Decoupled Queueing:** Amazon SQS (`CSVProcessingQueue`) buffers processing messages with a Dead-Letter Queue (`CSVProcessingDLQ`, max receives: 3) for fault isolation.
- **Serverless Processing & Alerts:** `Lambda-SQS-to-DynamoDB` parses queued messages, persists metadata to Amazon DynamoDB (`AutomationRecords`), and publishes automated email notifications via Amazon SNS (`AWS-Automation-Alerts`).
- **RESTful CRUD API:** Amazon API Gateway (`AWS-Automation-REST-API`, `prod` stage) integrated with `Lambda-API-CRUD` via Lambda Proxy Integration for `POST`, `GET`, `PUT`, and `DELETE` operations.
- **Scheduled Automation & Patch Compliance:** Amazon EventBridge Scheduler automates EC2 (`EventBridge-Test-Instance`) start and stop operations, while AWS Systems Manager Patch Manager runs OS patch compliance scans (`AWS-RunPatchBaseline`).
- **Monitoring & Security:** Amazon CloudWatch tracks Lambda invocations, duration, errors, and logs; AWS Secrets Manager (`automation/app-credentials`) securely stores application credentials; least-privilege IAM roles eliminate hardcoded keys.

## Repository Structure
```text
aws-serverless-event-driven-automation/
├── lambda/
│   ├── lambda_s3_to_sqs.py
│   ├── lambda_sqs_to_dynamodb.py
│   └── lambda_api_crud.py
├── AWS-Serverless-Automation-Report.pdf
└── README.md
