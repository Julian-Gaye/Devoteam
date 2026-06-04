import yaml
from pathlib import Path
from pydantic import BaseModel, model_validator

class ThresholdRange(BaseModel):
    low: float
    mid: float
    high: float

    @model_validator(mode='after')
    def validate_order(self) -> 'ThresholdRange':
        if not (self.low < self.mid < self.high):
            raise ValueError("Thresholds must be in an increasing order (low < mid < high)")
        return self

class MetricConfig(BaseModel):
    name: str
    unit: str | None = None
    threshold: ThresholdRange

class AnalysisConfig(BaseModel):
    metrics: dict[str, MetricConfig]

    @classmethod
    def load_from_yaml(cls, yaml_path: str) -> 'AnalysisConfig':
        path = Path(yaml_path)
        if not path.exists():
            raise FileNotFoundError(f"Configuration file not found at: {yaml_path}")
            
        with open(path, "r") as f:
            yaml_data = yaml.safe_load(f)
            
        return cls(metrics=yaml_data["analysis"])