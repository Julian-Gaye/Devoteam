from models.config_model import AnalysisConfig
from nodes.export import ExportNode
from nodes.ingestion import IngestionNode
from nodes.analysis import AnalysisNode
from nodes.recommendations import RecommendationNode

CONFIG_PATH = "config.yaml"
DATA_PATH = "data/input.json"
OUTPUT_PATH = "data/output.json"

ingestion_node = IngestionNode()
analysis_node = AnalysisNode(config=AnalysisConfig.load_from_yaml(CONFIG_PATH))
recommendation_node = RecommendationNode()
export_node = ExportNode()

raw_data = ingestion_node.ingest(DATA_PATH)
report = analysis_node.analyze(raw_data)
report = recommendation_node.recommend(report)
export_node.to_file(report, OUTPUT_PATH)