FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY src ./src
COPY config.example.yaml ./config.example.yaml
CMD ["python", "-m", "src.main", "--help"]