# ========================================
# SISTEMA DE ALOCAÇÃO ULTRA RÁPIDO
# Dockerfile para containerização
# ========================================

# Usar Python 3.11 slim como base
FROM python:3.11-slim

# Definir diretório de trabalho
WORKDIR /app

# Instalar dependências do sistema
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    && rm -rf /var/lib/apt/lists/*

# Copiar requirements primeiro (para cache de dependências)
COPY requirements.txt .

# Instalar dependências Python
RUN pip install --no-cache-dir -r requirements.txt

# Copiar código da aplicação
COPY . .

# Criar diretórios necessários
RUN mkdir -p data bancos_duckdb templates

# Expor porta da aplicação web
EXPOSE 5000

# Comando padrão para executar a aplicação web
CMD ["python", "app_web.py"]
