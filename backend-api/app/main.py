import os
import json
import boto3
from time import perf_counter
from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from .db import Base, engine, SessionLocal
from .models import Job
from .schemas import JobCreate, JobResponse
from .metrics import REQUEST_COUNT, REQUEST_LATENCY, metrics_response

Base.metadata.create_all(bind=engine)

app = FastAPI(title="CloudOps Insight Platform API")

AWS_REGION = os.getenv("AWS_REGION", "us-east-1")
SQS_QUEUE_URL = os.getenv("SQS_QUEUE_URL", "")
USE_LOCAL_QUEUE = os.getenv("USE_LOCAL_QUEUE", "true").lower() == "true"
LOCAL_QUEUE_FILE = os.getenv("LOCAL_QUEUE_FILE", "/shared/local_jobs_queue.jsonl")
CORS_ORIGINS = [
    origin.strip()
    for origin in os.getenv(
        "CORS_ORIGINS",
        "http://localhost:3000,http://127.0.0.1:3000"
    ).split(",")
    if origin.strip()
]

sqs = boto3.client("sqs", region_name=AWS_REGION) if not USE_LOCAL_QUEUE else None

app.add_middleware(
    CORSMiddleware,
    allow_origins=CORS_ORIGINS,
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

async def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.get("/health")
async def health():
    return {"status": "ok"}

@app.get("/metrics")
async def metrics():
    return metrics_response()

@app.post("/jobs", response_model=JobResponse)
async def create_job(payload: JobCreate, db: Session = Depends(get_db)):
    start = perf_counter()
    status_code = "200"
    try:
        job = Job(name=payload.name, input_path=payload.input_path, status="PENDING")
        db.add(job)
        db.commit()
        db.refresh(job)

        message = {"job_id": job.id, "name": job.name, "input_path": job.input_path}

        if USE_LOCAL_QUEUE:
            os.makedirs(os.path.dirname(LOCAL_QUEUE_FILE), exist_ok=True)
            with open(LOCAL_QUEUE_FILE, "a", encoding="utf-8") as f:
                f.write(json.dumps(message) + "\n")
        else:
            sqs.send_message(
                QueueUrl=SQS_QUEUE_URL,
                MessageBody=json.dumps(message)
            )

        return job
    except Exception:
        status_code = "500"
        raise
    finally:
        REQUEST_COUNT.labels("POST", "/jobs", status_code).inc()
        REQUEST_LATENCY.labels("POST", "/jobs").observe(perf_counter() - start)

@app.get("/jobs", response_model=list[JobResponse])
async def list_jobs(db: Session = Depends(get_db)):
    return db.query(Job).order_by(Job.id.desc()).all()

@app.get("/jobs/{job_id}", response_model=JobResponse)
async def get_job(job_id: int, db: Session = Depends(get_db)):
    job = db.query(Job).filter(Job.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return job