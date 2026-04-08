FROM python:3.11-slim

# Install system dependencies
RUN apt-get update && apt-get install -y \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Set working directory
WORKDIR /app

# Copy requirements first for better caching
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application files
COPY ai-email-manager.py .
COPY email_accounts.example.json .

# Create directories for config and logs
RUN mkdir -p /app/config /app/logs

# Set environment variables
ENV PYTHONUNBUFFERED=1
ENV CONFIG_PATH=/app/config/email_accounts.json
ENV LOG_PATH=/app/logs

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:11434/api/tags || exit 1

# Create cron job for email scanning
RUN echo "0 */6 * * * python /app/ai-email-manager.py >> /app/logs/cron.log 2>&1" | crontab -

# Start cron and keep container running
CMD ["sh", "-c", "cron && tail -f /dev/null"]

# Expose port for monitoring (optional)
EXPOSE 8080

# Labels for metadata
LABEL maintainer="Dario <dario@yenkis.ai>"
LABEL description="AI-powered email spam filtering with local Ollama models"
LABEL version="1.0.0"