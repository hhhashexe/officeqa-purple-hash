FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY agent.py .

ENV PORT=8080
ENV MODEL=smart
EXPOSE 8080

CMD ["python", "agent.py"]
