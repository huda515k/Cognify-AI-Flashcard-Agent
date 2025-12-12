FROM python:3.11-slim

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV PYTHONPATH=/app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Set work directory
WORKDIR /app

# Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY agents/cognify_wrapper/ ./agents/cognify_wrapper/
COPY shared/ ./shared/
COPY config/ ./config/

# Expose port
EXPOSE 5020

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD python -c "import httpx; httpx.get('http://localhost:5020/health', timeout=2)" || exit 1

# Run the application
CMD ["uvicorn", "agents.cognify_wrapper.app:app", "--host", "0.0.0.0", "--port", "5020"]
