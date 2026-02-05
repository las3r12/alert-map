FROM python:3.11

WORKDIR /app

COPY . .

RUN pip install -r requirements.txt

EXPOSE 8000

ENTRYPOINT ["python", "-m", "uvicorn", "--host", "0.0.0.0", "--port", "80", "alertmap.asgi:application"]