FROM python:3.12-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app.py ./app.py

ENV OUTPUT_DIR=/data
RUN useradd -m worker && mkdir -p /data && chown -R worker:worker /data /app
USER worker

ENTRYPOINT ["python", "-u", "app.py"]
