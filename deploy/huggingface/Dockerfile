# Space Hugging Face (SDK Docker) du tableau de bord « Aide à la navigation terrestre par la recherche opérationnelle ».
# Le code est cloné depuis le dépôt GitHub public au moment de la construction : pour publier une nouvelle version,
# pousser sur GitHub (branche main), puis « Factory rebuild » dans les réglages du Space.
# Les identifiants Neo4j (NEO4J_URI, NEO4J_USER, NEO4J_PASSWORD) sont des secrets du Space, jamais écrits dans l'image.
FROM python:3.14.2-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    STREAMLIT_BROWSER_GATHER_USAGE_STATS=false \
    STREAMLIT_SERVER_HEADLESS=true

RUN apt-get update && apt-get install -y --no-install-recommends git \
 && rm -rf /var/lib/apt/lists/* \
 && useradd --create-home --uid 1000 user

ARG DEPOT=https://github.com/Fedi-Jouili/alexandre-terrestrial-navigation.git
ARG BRANCHE=main
RUN git clone --depth 1 --branch "$BRANCHE" "$DEPOT" /app \
 && pip install --no-cache-dir -r /app/requirements.txt \
 && chown -R user:user /app

USER user
WORKDIR /app
EXPOSE 7860

CMD ["streamlit", "run", "app_ro.py", "--server.address=0.0.0.0", "--server.port=7860", \
     "--server.enableXsrfProtection=false", "--server.enableCORS=false"]
