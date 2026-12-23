FROM python:3.11-slim
WORKDIR /app

# Copia dependencias primeiro para aproveitar cache de camadas
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copia o codigo da aplicacao
COPY app.py .

# Usuario nao-root por seguranca
RUN useradd -m appuser
USER appuser

EXPOSE 8080
CMD ["python3", "app.py"]
