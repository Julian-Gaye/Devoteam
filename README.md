# Optimisation de l’Infrastructure Technique pour Jean (CTO)

## Présentation de l'Architecture

L'application est structurée autour d'une architecture multi-nœuds où chaque étape succède à la précédente pour transformer et enrichir les données :

1. **Nœud d'Ingestion (`IngestionNode`) :** Lit les logs depuis un fichier JSON, puis les valide avec le schéma `InputLog`.
2. **Nœud d'Analyse (`AnalysisNode`) :** Évalue les métriques des logs (CPU, mémoire, latence, disque, IO Wait, taux d'erreur) en fonction des seuils configurés dans `config.yaml`. Ce nœud calcule également les indicateurs globaux (moyennes, maximums) et synthétise le dernier statut des différents services (Base de données, API Gateway, Cache).
3. **Nœud de Recommandation (`RecommendationNode`) :** Utilise les anomalies détectées et les indicateurs globaux pour construire un prompt et l'envoyer à Gemini afin de générer des recommandations d'optimisation (ex: répartition de charge, auto-scaling, mise en cache).
4. **Nœud d'Export (`ExportNode`) :** Exporte le rapport final dans un fichier JSON.

## Guide de Démarrage

### Prérequis

- Installer Python (voir https://www.python.org/downloads/)
- Générer une clé API Google Gemini (free-tier) (voir https://ai.google.dev/gemini-api/docs/api-key)

### Installation

1. Clonez le dépôt et placez-vous à la racine du projet.
2. Créez un fichier `.env` à la racine du projet :
   ```env
   GOOGLE_API_KEY=votre_cle_api_gemini
   GEMINI_MODEL=gemini_model_to_use (ex: gemini-3.5-flash)
   ```
3. Installez les dépendances :

```bash
pip install -r ./requirements.txt
```

### Configuration

Les seuils de détection d'anomalies peuvent être modifiés dans `config.yaml`. Par exemple :

```yaml
analysis:
  cpu:
    name: cpu_usage
    unit: "%"
    threshold:
      low: 70.0
      mid: 85.0
      high: 95.0
```

### Exécution

Lancez le pipeline de traitement en exécutant `main.py` :

```bash
python main.py
```

Le script lira `data/input.json`, effectuera l'analyse des métriques, demandera des recommandations à l'IA, puis écrira le rapport final dans `data/output.json`.

## Modèles de Données

### Format des Logs d'Entrée

Les logs sont validés à l'aide de Pydantic à partir du fichier JSON contenant une liste de métriques et leur valeur (utilisation CPU/mémoire, espace disque, connexions actives, consommation électrique, etc) et l'état de santé des services (`online`, `degraded`, `offline`).

### Format du Rapport de Sortie

Le rapport généré est conforme au schéma JSON suivant :

- **`timestamp`** : Horodatage ISO 8601 du dernier log traité.
- **`insights`** : Statistiques globales calculées (latence moyenne, CPU max, mémoire max, taux d'erreur, uptime).
- **`anomalies`** : Liste des anomalies détectées avec la métrique concernée, sa valeur, le seuil franchi, la sévérité (`low` | `medium` | `high`) et une description.
- **`recommendations`** : Actions concrètes d'optimisation proposées (action, cible, paramètres, bénéfice estimé).
- **`service_status_summary`** : Tableau regroupant les services selon leur dernier statut connu.

## Note

Le dépôt contient un exemple de log d'entrée (`data/input.json`) et un exemple de rapport généré en sortie (`data/output.json`)
