FROM python:3.11-slim
WORKDIR /service
COPY requirements-serving.lock .
RUN pip install --no-cache-dir -r requirements-serving.lock
COPY app app
COPY release release
USER 10001
EXPOSE 8000
CMD ["python","-m","uvicorn","app.main:app","--host","0.0.0.0","--port","8000"]
