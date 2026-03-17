from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST
from fastapi import Response

REQUEST_COUNT = Counter(
    "cloudops_api_requests_total",
    "Total API requests",
    ["method", "endpoint", "status"]
)

REQUEST_LATENCY = Histogram(
    "cloudops_api_request_latency_seconds",
    "API request latency",
    ["method", "endpoint"]
)

def metrics_response():
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)