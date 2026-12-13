FROM python:3.11-slim
WORKDIR /app
COPY . .
RUN pip install --no-cache-dir .
EXPOSE 8501
CMD ["python","-m","streamlit","run","src/app.py","--server.address=0.0.0.0"]
