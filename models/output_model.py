from typing import Literal
from pydantic import BaseModel

class Insights(BaseModel):
    average_latency_ms: float
    max_cpu_usage: float
    max_memory_usage: float
    error_rate: float
    uptime_seconds: float

class Anomaly(BaseModel):
    metric: str
    value: float
    threshold: float
    severity: Literal["low", "medium", "high"]
    description: str

class Parameter(BaseModel):
    key: str
    value: str

class Recommendation(BaseModel):
    id: str
    action: str
    target: str
    parameters: list[Parameter]
    benefit_estimate: str

class ServiceStatusSummary(BaseModel):
    online: list[str]
    degraded: list[str]
    offline: list[str]

class Report(BaseModel):
    timestamp: str
    insights: Insights
    anomalies: list[Anomaly]
    recommendations: list[Recommendation]
    service_status_summary: ServiceStatusSummary