FROM python:3.12-slim
RUN apt-get update && apt-get install -y ffmpeg
WORKDIR /app
COPY . .
RUN pip install -r requirements.txt
CMD gunicorn --timeout 300 -b 0.0.0.0:${PORT:-10000} app:app
