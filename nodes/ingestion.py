import json
from models.input_log_model import InputLog

class IngestionNode():
    def ingest(self, input_log_path: str) -> list[InputLog]:
        with open(input_log_path, 'r') as f:
            data = json.load(f)
        return [InputLog(**item) for item in data]