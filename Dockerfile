FROM python:3.12-slim
WORKDIR /app
ENV PYTHONUTF8=1 PYTHONDONTWRITEBYTECODE=1
COPY inpatient/ ./inpatient/
COPY main.py ./main.py
CMD ["python", "main.py"]
