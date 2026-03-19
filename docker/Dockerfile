# 1. Minimal Python image to reduce attack surface
FROM python:3.11-slim

# 2. Security/performance: prevent Python from writing bytecode cache
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# 3. [Security] Create non-root user (appuser) with restricted privileges
RUN addgroup --system appgroup && \
    adduser --system --ingroup appgroup appuser

# 4. Set working directory
WORKDIR /app

# 5. Copy application code into container
COPY app.py .

# 6. Grant ownership to non-root user only
RUN chown -R appuser:appgroup /app

# 7. [Security] All subsequent commands run as appuser, not root
USER appuser

# 8. Container startup command
CMD ["python", "app.py"]

# 9. Health check: verify container is running as non-root
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
  CMD python -c "import os; exit(0 if os.getuid() != 0 else 1)" || exit 1
