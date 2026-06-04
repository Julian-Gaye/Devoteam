from google import genai
import os
from dotenv import load_dotenv

from models.output_model import Recommendation, Report
import json
from pydantic.json import pydantic_encoder

class RecommendationNode():
    _PROMPT_TEMPLATE = """
    Ton objectif est d'analyser un ensemble d'anomalies déjà détectées sur notre infrastructure et de générer un rapport de synthèse incluant des recommandations d'optimisation concrètes.

    ### STRUCTURE DES ANOMALIES FOURNIES EN ENTRÉE
    Tu reçois une liste d'anomalies identifiées en amont par notre système. Chaque anomalie suit cette structure :
    {{ "metric": "string", "value": "number", "threshold": "number", "severity": "string", "description": "string" }}

    ### TRAVAIL ATTENDU
    Pour chaque recommandation d'optimisation que tu imagines face aux anomalies, tu dois alimenter la liste `recommendations` en respectant scrupuleusement cette structure pour chaque objet :
    - **action** : Le titre de l'action concrète à mener (ex: "Ajustement des ressources").
    - **target** : Le composant ou le service cible concerné (ex: "api_gateway", "database").
    - **parameters** : Un objet JSON (dictionnaire clé-valeur) contenant les paramètres techniques précis (ex: {{"min_replicas": "2", "max_replicas": "5"}}).
    - **benefit_estimate** : Une explication claire en français décrivant le bénéfice attendu pour la PME (ex: "Permettra de stabiliser la latence sous les 150ms et d'absorber les pics de trafic.").

    ### RECHERCHE DE CORRÉLATIONS TEMPORELLES
    Tu dois prêter une attention particulière aux timestamps des anomalies fournies :
    - Identifie si certaines anomalies se produisent de manière cyclique, périodique ou à des heures fixes (ex: toutes les nuits à 00:00, toutes les X heures, ou à chaque début d'heure).
    - Ces motifs indiquent souvent un conflit avec des tâches planifiées (Cron Jobs), des scripts de sauvegarde (backups) ou des batchs de synchronisation.
    - Si un motif temporel est détecté, mentionne-le explicitement dans la description de l'anomalie concernée et adapte ta recommandation en conséquence.

    ### EXEMPLES DE RECOMMANDATIONS DE RÉFÉRENCE
    - **Répartition de charge (Load Balancing)** : Si trafic réseau élevé, connexions actives saturées ou API Gateway dégradée.
    - **Ajustement des ressources (Scaling Horizontal/Vertical)** : Si saturation régulière du CPU ou de la mémoire.
    - **Pooling de connexions (Connection Pooling)** : Si la base de données tombe fréquemment 'offline' ou taux d'erreur élevé avec CPU normal.
    - **Stratégie de mise en cache (Caching)** : Si la latence augmente et que le cache est dégradé.

    ### DONNÉES À ANALYSER
    Indicateurs globaux calculés (Insights) : {insights}
    Résumé des statuts de services : {status_summary}
    Liste des anomalies détectées : {anomalies}
    """

    def __init__(self) -> None:
        load_dotenv()
        self.client = genai.Client(api_key=os.getenv("GOOGLE_API_KEY"))

    def _populate_prompt(self, insights: str, status_summary: str, anomalies: str) -> str:
        return self._PROMPT_TEMPLATE.format(
            insights=insights,
            status_summary=status_summary,
            anomalies=anomalies
        )
    
    def _add_incremental_id(self, recommendations: list[Recommendation], first_id : int = 1):
        current_id = first_id
        for recommendation in recommendations:
            recommendation.id = str(current_id)
            current_id += 1

    def recommend(self, report: Report) -> Report:
        if len(report.anomalies) == 0:
            report.recommendations = []
            return report
        
        prompt = self._populate_prompt(
            insights=str(report.insights.model_dump()),
            status_summary=str(report.service_status_summary.model_dump()),
            anomalies=str(json.dumps(report.anomalies, default=pydantic_encoder))
        )

        response = self.client.models.generate_content(
            model=os.getenv("GEMINI_MODEL"),
            contents=prompt, 
            config={
                "response_mime_type": "application/json",
                "response_schema": list[Recommendation]
            }
        )

        recommendations: list[Recommendation] = response.parsed

        self._add_incremental_id(recommendations)

        report.recommendations = recommendations

        return report