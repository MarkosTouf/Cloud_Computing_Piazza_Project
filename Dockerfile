FROM python:3.12.10-slim

WORKDIR /app_piazza

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY ./app_piazza/ .

RUN mkdir -p /data

EXPOSE 8000

CMD ["uvicorn", "main:piazza", "--host", "0.0.0.0", "--port", "8000"]