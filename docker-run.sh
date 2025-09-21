#!/bin/bash
# ========================================
# SCRIPT PARA EXECUTAR COM DOCKER
# ========================================

echo "🐳 SISTEMA DE ALOCAÇÃO ULTRA RÁPIDO - DOCKER"
echo "============================================================"

# Verificar se Docker está instalado
if ! command -v docker &> /dev/null; then
    echo "❌ Docker não está instalado!"
    echo "📥 Instale o Docker Desktop: https://www.docker.com/products/docker-desktop"
    exit 1
fi

# Verificar se Docker Compose está disponível
if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose não está instalado!"
    echo "📥 Instale o Docker Compose: https://docs.docker.com/compose/install/"
    exit 1
fi

echo "✅ Docker encontrado!"

# Criar diretórios necessários
echo "📁 Criando diretórios..."
mkdir -p data bancos_duckdb templates

# Verificar se há dados
if [ ! -f "data/pacientes.xml" ]; then
    echo "⚠️  ATENÇÃO: Arquivo data/pacientes.xml não encontrado!"
    echo "📋 Coloque seus arquivos XML na pasta 'data/' antes de executar"
    echo "   - data/pacientes.xml"
    echo "   - data/medicos.xml"
    echo "   - data/hospitais.xml"
    echo "   - data/estados.xml"
    echo "   - data/municipios.xml"
    echo ""
    read -p "Deseja continuar mesmo assim? (y/N): " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
fi

echo "🚀 Iniciando aplicação com Docker Compose..."
echo ""

# Executar com Docker Compose
docker-compose up --build

echo ""
echo "✅ Aplicação finalizada!"
echo "🌐 Acesse: http://localhost:5000"
