# Local/container alternative to the EC2 deploy in terraform/
FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY src/ src/
COPY display.py .
EXPOSE 8501
CMD ["streamlit", "run", "display.py", "--server.port=8501", "--server.address=0.0.0.0"]
