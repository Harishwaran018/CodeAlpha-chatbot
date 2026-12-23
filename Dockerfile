FROM python:3.13-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 DB_PATH=/data/cloud.db
WORKDIR /app
RUN useradd -m -u 10001 studio && mkdir /data && chown studio /data
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY main.py model.py training.json ./
COPY web web
USER studio
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s --start-period=30s CMD python -c "import os,urllib.request; urllib.request.urlopen('http://127.0.0.1:'+os.getenv('PORT','8000')+'/health',timeout=4)"
CMD ["sh","-c","exec python -m uvicorn main:app --host 0.0.0.0 --port ${PORT:-8000} --no-access-log"]
