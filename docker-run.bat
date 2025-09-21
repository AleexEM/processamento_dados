@echo off
REM ========================================
REM SCRIPT PARA EXECUTAR COM DOCKER (Windows)
REM ========================================

echo 🐳 SISTEMA DE ALOCAÇÃO ULTRA RÁPIDO - DOCKER
echo ============================================================

REM Verificar se Docker está instalado
docker --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Docker não está instalado!
    echo 📥 Instale o Docker Desktop: https://www.docker.com/products/docker-desktop
    pause
    exit /b 1
)

REM Verificar se Docker Compose está disponível
docker-compose --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Docker Compose não está instalado!
    echo 📥 Instale o Docker Compose: https://docs.docker.com/compose/install/
    pause
    exit /b 1
)

echo ✅ Docker encontrado!

REM Criar diretórios necessários
echo 📁 Criando diretórios...
if not exist "data" mkdir data
if not exist "bancos_duckdb" mkdir bancos_duckdb
if not exist "templates" mkdir templates

REM Verificar se há dados
if not exist "data\pacientes.xml" (
    echo ⚠️  ATENÇÃO: Arquivo data\pacientes.xml não encontrado!
    echo 📋 Coloque seus arquivos XML na pasta 'data\' antes de executar
    echo    - data\pacientes.xml
    echo    - data\medicos.xml
    echo    - data\hospitais.xml
    echo    - data\estados.xml
    echo    - data\municipios.xml
    echo.
    set /p continue="Deseja continuar mesmo assim? (y/N): "
    if /i not "%continue%"=="y" exit /b 1
)

echo 🚀 Iniciando aplicação com Docker Compose...
echo.

REM Executar com Docker Compose
docker-compose up --build

echo.
echo ✅ Aplicação finalizada!
echo 🌐 Acesse: http://localhost:5000
pause
