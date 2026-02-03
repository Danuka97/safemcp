# ==========================================
# STAGE 1: Builder - Install dependencies
# ==========================================
FROM python:3.11-slim as builder

# Why 3.11-slim? 
# - 3.11: Latest stable Python
# - slim: 50% smaller than full image (150MB vs 300MB)

# Set working directory
WORKDIR /app

# Install system dependencies for Python packages
# Why? Some packages need compilation tools
RUN apt-get update && apt-get install -y \
    gcc \
    curl \
    && rm -rf /var/lib/apt/lists/*
# rm -rf /var/lib/apt/lists/* = Clean up to reduce image size

# Copy only requirements first (for layer caching)
COPY requirements.txt .

# Install Python packages to /app/packages
# Why --target? Isolate packages for next stage
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt --target=/app/packages

# ==========================================
# STAGE 2: Runtime - Final minimal image
# ==========================================
FROM python:3.11-slim

# Set labels (metadata)
LABEL maintainer="danuka@example.com"
LABEL version="1.0"
LABEL description="MCP Server with Authentication"

# Create non-root user for security
# Why? Root user = dangerous if container is compromised
RUN groupadd -r mcpuser && \
    useradd -r -g mcpuser -u 1000 mcpuser && \
    mkdir -p /app /app/logs && \
    chown -R mcpuser:mcpuser /app

# Set working directory
WORKDIR /app

# Copy installed packages from builder stage
COPY --from=builder /app/packages /app/packages

# Set Python path to find packages
ENV PYTHONPATH=/app/packages:$PYTHONPATH

# Copy application code
COPY --chown=mcpuser:mcpuser src/ ./src/
COPY --chown=mcpuser:mcpuser requirements.txt .

# Switch to non-root user
USER mcpuser

# Expose port (documentation only, not enforced)
EXPOSE 8000

# Health check (Docker will check if container is healthy)
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

# Set environment variables (can be overridden at runtime)
ENV PYTHONUNBUFFERED=1 \
    ENVIRONMENT=production \
    PORT=8000

# Run the application
CMD ["python", "-m", "uvicorn", "src.main:app", "--host", "0.0.0.0", "--port", "8000"]