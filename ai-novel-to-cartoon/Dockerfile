
FROM python:3.11-slim

WORKDIR /app

RUN apt-get update &amp;&amp; apt-get install -y \
    ffmpeg \
    &amp;&amp; rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

RUN mkdir -p /app/assets \
    &amp;&amp; mkdir -p /app/assets/videos \
    &amp;&amp; mkdir -p /app/assets/projects \
    &amp;&amp; mkdir -p /app/assets/cache \
    &amp;&amp; mkdir -p /app/assets/translations \
    &amp;&amp; mkdir -p /app/assets/batch \
    &amp;&amp; mkdir -p /app/assets/style_transfer \
    &amp;&amp; mkdir -p /app/assets/comments \
    &amp;&amp; mkdir -p /app/assets/interaction \
    &amp;&amp; mkdir -p /app/assets/danmaku

EXPOSE 8501

ENV STREAMLIT_SERVER_PORT=8501
ENV STREAMLIT_SERVER_ADDRESS=0.0.0.0
ENV STREAMLIT_SERVER_HEADLESS=true
ENV STREAMLIT_SERVER_ENABLECORS=false

CMD ["streamlit", "run", "app.py"]
