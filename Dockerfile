FROM python:3.11-slim

# Set working directory
WORKDIR /application
ENV PYTHONUNBUFFERED=1
# Copy requirements and install
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the application code
COPY application/ application/

# Expose port (optional, helps readability)
EXPOSE 8000

# Run Uvicorn with logging enabled
CMD ["uvicorn", "application.main:app", "--host", "0.0.0.0", "--port", "8000", "--log-level", "info"]
