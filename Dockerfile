FROM python:3.11-slim

WORKDIR /application
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY application application

CMD ["uvicorn", "application.main:app", "--host", "0.0.0.0", "--port", "8000"]
