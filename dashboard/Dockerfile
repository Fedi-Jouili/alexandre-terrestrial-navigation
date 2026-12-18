# Image du dashboard Streamlit du projet « Alexandre le Grand — Le conquérant optimal ? ».
#
# L'image ne contient que Python et les bibliothèques épinglées. Le code, les données et les résultats ne sont
# pas copiés : compose.yaml monte le projet en lecture seule sur /app, si bien que le dashboard lit exactement les
# fichiers vérifiés du dépôt et ne peut pas les modifier. Le mot de passe Neo4j arrive par variable
# d'environnement (compose.yaml, lu dans .env) ; il n'est jamais écrit dans l'image.
FROM python:3.14.2-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    STREAMLIT_BROWSER_GATHER_USAGE_STATS=false \
    STREAMLIT_SERVER_HEADLESS=true

COPY requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir -r /tmp/requirements.txt \
 && useradd --create-home --uid 10001 dashboard

USER dashboard
WORKDIR /app
EXPOSE 8501

# 0.0.0.0 à l'intérieur du conteneur ; compose.yaml ne publie le port que sur 127.0.0.1 de la machine hôte.
CMD ["streamlit", "run", "dashboard/app.py", "--server.address=0.0.0.0", "--server.port=8501"]
