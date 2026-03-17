# CloudOps Insight Platform

A production-style DevOps/SRE portfolio project demonstrating AWS architecture, Terraform, Docker, GitHub Actions CI/CD, observability, DevSecOps, and resilient async processing.

## Architecture
- Frontend: React
- Backend: FastAPI
- Worker: Python
- Database: PostgreSQL
- Queue: SQS
- Storage: S3
- Infra: Terraform
- CI/CD: GitHub Actions
- Monitoring: Prometheus + Grafana
- Logs: CloudWatch

## Goals
- Demonstrate cloud-native architecture on AWS
- Build reusable Terraform modules
- Implement CI/CD with security checks
- Show SRE operational practices with metrics, alerts, and SLOs
- Validate resiliency with DLQ, backups, and restore testing

## Local Run
```bash
make up
make smoke