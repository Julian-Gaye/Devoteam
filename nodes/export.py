import json

from models.output_model import Report

class ExportNode():
    def to_file(self, report: Report, output_path: str) -> None:
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(report.model_dump(), f, ensure_ascii=False, indent=2)