FROM python:3.11-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY gmail_bulk_delete.py .

# Create volume mount points for credentials
VOLUME ["/app/credentials"]

# Set environment variable for credentials path
ENV CREDENTIALS_PATH=/app/credentials

CMD ["python", "gmail_bulk_delete.py"]
