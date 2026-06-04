from models.input_log_model import StatusEnum
from models.output_model import ServiceStatusSummary, Insights, Report, Anomaly
from models.config_model import AnalysisConfig, ThresholdRange
from models.input_log_model import InputLog

class AnalysisNode():
    def __init__(self, config: AnalysisConfig):
        self.config = config

    def _evaluate_metric(self, metric_name: str, value: float, threshold_config: ThresholdRange, timestamp: str, display_unit: str = "") -> Anomaly | None:
        if value < threshold_config.low:
            return None

        if value >= threshold_config.high:
            severity = "high"
            threshold = threshold_config.high
        elif value >= threshold_config.mid:
            severity = "medium"
            threshold = threshold_config.mid
        else:
            severity = "low"
            threshold = threshold_config.low

        description = f"[{timestamp}] {metric_name}: {value}{display_unit} (Threshold {severity}: {threshold})"

        return Anomaly(
            metric=metric_name,
            value=value,
            threshold=threshold,
            severity=severity,
            description=description
        )

    def analyze(self, logs: list[InputLog]) -> Report:
        total_latency_ms = 0.0
        max_cpu_usage = 0.0
        max_memory_usage = 0.0
        total_error_rate = 0.0

        anomalies: list[Anomaly] = []

        for log in logs:
            log_dict = log.model_dump()
            total_latency_ms += log.latency_ms
            max_cpu_usage = max(max_cpu_usage, log.cpu_usage)
            max_memory_usage = max(max_memory_usage, log.memory_usage)
            total_error_rate += log.error_rate

            for _, metric in self.config.metrics.items():
                anomaly = self._evaluate_metric(metric.name, 
                                                log_dict[metric.name], 
                                                metric.threshold, 
                                                log.timestamp, 
                                                metric.unit or "")
                if anomaly:
                    anomalies.append(anomaly)
            
        average_latency_ms = total_latency_ms / len(logs)
        error_rate = total_error_rate / len(logs)

        last_log = logs[-1]

        service_statuses = {possible_status: [service for service, status in last_log.service_status.items() if status == possible_status] 
                for possible_status in StatusEnum}
        
        service_status_summary = ServiceStatusSummary(**service_statuses)
        
        return Report(
            timestamp=last_log.timestamp,
            insights=Insights(
                average_latency_ms=average_latency_ms,
                max_cpu_usage=max_cpu_usage,
                max_memory_usage=max_memory_usage,
                error_rate=error_rate,
                uptime_seconds=last_log.uptime_seconds
            ),
            anomalies=anomalies,
            recommendations=[],
            service_status_summary=service_status_summary
        )