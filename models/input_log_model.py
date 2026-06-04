from enum import Enum

from pydantic import BaseModel

class StatusEnum(str, Enum):
    ONLINE = "online"
    DEGRADED = "degraded"
    OFFLINE = "offline"

class InputLog(BaseModel):
    timestamp: str
    cpu_usage: int
    memory_usage: int
    latency_ms: int
    disk_usage: int
    network_in_kbps: int
    network_out_kbps: int
    io_wait: int
    thread_count: int
    active_connections: int
    error_rate: float
    uptime_seconds: int
    temperature_celsius: int
    power_consumption_watts: int
    service_status: dict[str, StatusEnum]