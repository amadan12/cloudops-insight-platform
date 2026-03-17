import json
import os
import time
import boto3
from sqlalchemy import create_engine, text

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://cloudops:cloudops@db:5432/cloudops"
)
AWS_REGION = os.getenv("AWS_REGION", "us-east-1")
SQS_QUEUE_URL = os.getenv("SQS_QUEUE_URL", "")
USE_LOCAL_QUEUE = os.getenv("USE_LOCAL_QUEUE", "true").lower() == "true"
LOCAL_QUEUE_FILE = os.getenv("LOCAL_QUEUE_FILE", "/shared/local_jobs_queue.jsonl")
LOCAL_QUEUE_SEEN_FILE = os.getenv("LOCAL_QUEUE_SEEN_FILE", "/shared/local_jobs_seen.txt")

engine = create_engine(DATABASE_URL, pool_pre_ping=True)

def process_job(job_id: int):
    with engine.begin() as conn:
        conn.execute(
            text("UPDATE jobs SET status = :status WHERE id = :job_id"),
            {"status": "PROCESSING", "job_id": job_id}
        )

    time.sleep(3)

    with engine.begin() as conn:
        conn.execute(
            text("UPDATE jobs SET status = :status, result = :result WHERE id = :job_id"),
            {"status": "COMPLETED", "result": f'Processed job {job_id}', "job_id": job_id}
        )

def poll_local_queue():
    seen = set()

    os.makedirs(os.path.dirname(LOCAL_QUEUE_FILE), exist_ok=True)

    if os.path.exists(LOCAL_QUEUE_SEEN_FILE):
        with open(LOCAL_QUEUE_SEEN_FILE, "r", encoding="utf-8") as f:
            seen = set(line.strip() for line in f if line.strip())

    while True:
        if os.path.exists(LOCAL_QUEUE_FILE):
            with open(LOCAL_QUEUE_FILE, "r", encoding="utf-8") as f:
                for idx, line in enumerate(f):
                    key = str(idx)
                    if key in seen:
                        continue
                    payload = json.loads(line)
                    process_job(int(payload["job_id"]))
                    seen.add(key)
                    with open(LOCAL_QUEUE_SEEN_FILE, "a", encoding="utf-8") as sf:
                        sf.write(key + "\n")
        time.sleep(5)

def poll_sqs():
    sqs = boto3.client("sqs", region_name=AWS_REGION)
    while True:
        response = sqs.receive_message(
            QueueUrl=SQS_QUEUE_URL,
            MaxNumberOfMessages=1,
            WaitTimeSeconds=10
        )
        messages = response.get("Messages", [])
        for msg in messages:
            payload = json.loads(msg["Body"])
            process_job(int(payload["job_id"]))
            sqs.delete_message(
                QueueUrl=SQS_QUEUE_URL,
                ReceiptHandle=msg["ReceiptHandle"]
            )

if __name__ == "__main__":
    if USE_LOCAL_QUEUE:
        poll_local_queue()
    else:
        poll_sqs()