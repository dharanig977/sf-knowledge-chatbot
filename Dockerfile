# Dockerfile - how Hugging Face Spaces (or any container host) builds and runs the app.
#
# WHAT:  A recipe: start from Python, install our libraries, copy our code, run uvicorn.
# WHY:   Hugging Face Spaces reads this file and runs the app online for free,
#        so nothing needs to be installed on your own computer.
# WHERE: Used automatically by the Space (the README's "sdk: docker" line tells it to).
FROM python:3.12-slim

# Hugging Face Spaces runs containers as user 1000; create it so files are writable.
RUN useradd -m -u 1000 user
USER user
ENV HOME=/home/user \
    PATH=/home/user/.local/bin:$PATH \
    FASTEMBED_CACHE_PATH=/home/user/.cache/fastembed \
    PYTHONUNBUFFERED=1
WORKDIR /home/user/app

COPY --chown=user requirements.txt .
RUN pip install --no-cache-dir --upgrade pip && pip install --no-cache-dir -r requirements.txt

# Download the embedding model during the build, so the app starts fast.
RUN python -c "from fastembed import TextEmbedding; TextEmbedding('nomic-ai/nomic-embed-text-v1.5-Q')"

COPY --chown=user . .

# Hugging Face Spaces expects the web app on port 7860.
EXPOSE 7860
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "7860"]
