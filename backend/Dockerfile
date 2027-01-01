FROM python:3.14-slim

WORKDIR /app

# SSRF protection: reject loopback, private, link-local, etc.
# Scraped pages must not access internal LeadOps services.

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

COPY pyproject.toml .
# No requirements.txt, using pyproject.toml
RUN pip install .

COPY . .

# Build and serve React assets
# In a real setup we would COPY from a frontend builder stage
# For now, we scaffold.

EXPOSE 8080

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8080"]
