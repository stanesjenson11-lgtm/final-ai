# LLM Server Dockerfile (Mistral/CodeLLama)
FROM nvidia/cuda:12.2.0-runtime-ubuntu22.04

WORKDIR /app

# Install Python and dependencies
RUN apt-get update && apt-get install -y \
    python3.11 \
    python3-pip \
    git \
    && rm -rf /var/lib/apt/lists/*

# Install Ollama or similar LLM serving framework
RUN pip install --no-cache-dir \
    fastapi \
    uvicorn \
    torch \
    transformers

# Copy LLM serving script
COPY llm_serve.py .

# Expose port
EXPOSE 8001

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=60s --retries=3 \
    CMD python3 -c \"import requests; requests.get('http://localhost:8001/health')\" || exit 1

# Run LLM server
CMD [\"python3\", \"llm_serve.py\"]
