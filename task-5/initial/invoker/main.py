import os
import requests
from fastapi import FastAPI
from pydantic import BaseModel

from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor
from opentelemetry.exporter.zipkin.json import ZipkinExporter
from opentelemetry.instrumentation.requests import RequestsInstrumentor

SERVICE_NAME = os.getenv("OTEL_SERVICE_NAME", "invoker")
ZIPKIN_ENDPOINT = os.getenv("ZIPKIN_ENDPOINT", "http://zipkin:9411/api/v2/spans")
TARGET_URL = os.getenv("TARGET_URL", "http://app:8080/start/job")

provider = TracerProvider()
zipkin_exporter = ZipkinExporter(
    endpoint=ZIPKIN_ENDPOINT,
    local_node_ipv4="0.0.0.0",
)
provider.add_span_processor(BatchSpanProcessor(zipkin_exporter))
trace.set_tracer_provider(provider)
tracer = trace.get_tracer(SERVICE_NAME)

RequestsInstrumentor().instrument()

app = FastAPI(title="invoker")

class TriggerResponse(BaseModel):
    status: str
    code: int

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/trigger", response_model=TriggerResponse)
def trigger_job():
    with tracer.start_as_current_span("trigger-batch") as span:
        span.set_attribute("http.method", "GET")
        span.set_attribute("target.uri", TARGET_URL)
        resp = requests.get(TARGET_URL, timeout=10)
        span.set_attribute("http.status_code", resp.status_code)
        return TriggerResponse(status="ok", code=resp.status_code)
