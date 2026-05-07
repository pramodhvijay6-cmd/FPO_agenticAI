# Dockerfile for Multi-Agent Gateway (FastAPI + Agents)

FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements from root
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy necessary modules from the root context
COPY agents ./agents
COPY ml_pipeline ./ml_pipeline
COPY api_gateway ./api_gateway
# Set working directory to api_gateway for running the server
WORKDIR /app/api_gateway

# Expose port
EXPOSE 8000

# Run application (default to 8001 as per user request/code)
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8001"]