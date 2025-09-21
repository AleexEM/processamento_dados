# 🐳 Sistema de Alocação Ultra Rápido - Docker

Este documento explica como executar o sistema usando Docker.

## 📋 Pré-requisitos

### 1. Docker Desktop
- **Windows/Mac**: [Docker Desktop](https://www.docker.com/products/docker-desktop)
- **Linux**: [Docker Engine](https://docs.docker.com/engine/install/)

### 2. Docker Compose
- Geralmente vem junto com o Docker Desktop
- **Linux**: `sudo apt-get install docker-compose-plugin`

## 🚀 Execução Rápida

### Windows:
```bash
# Executar script automático
docker-run.bat
```

### Linux/Mac:
```bash
# Dar permissão de execução
chmod +x docker-run.sh

# Executar script automático
./docker-run.sh
```

### Manual:
```bash
# 1. Criar diretórios
mkdir -p data bancos_duckdb templates

# 2. Colocar arquivos XML na pasta data/
# - data/pacientes.xml
# - data/medicos.xml
# - data/hospitais.xml
# - data/estados.xml
# - data/municipios.xml

# 3. Executar
docker-compose up --build
```

## 📁 Estrutura de Arquivos

```
projeto/
├── Dockerfile              # Configuração do container
├── docker-compose.yml      # Orquestração dos serviços
├── docker-run.sh          # Script Linux/Mac
├── docker-run.bat         # Script Windows
├── requirements.txt       # Dependências Python
├── data/                  # Arquivos XML (montado como volume)
├── bancos_duckdb/         # Bancos de dados (persistente)
├── templates/             # Templates HTML
└── *.py                   # Código da aplicação
```

## 🔧 Comandos Docker Úteis

### Construir imagem:
```bash
docker build -t sistema-alocacao .
```

### Executar container:
```bash
docker run -p 5000:5000 -v ./data:/app/data -v ./bancos_duckdb:/app/bancos_duckdb sistema-alocacao
```

### Ver logs:
```bash
docker-compose logs -f
```

### Parar serviços:
```bash
docker-compose down
```

### Limpar tudo:
```bash
docker-compose down -v
docker system prune -a
```

## 🌐 Acesso

Após executar, acesse:
- **Interface Web**: http://localhost:5000
- **API**: http://localhost:5000/api/

## 📊 Volumes Persistentes

Os seguintes diretórios são montados como volumes:
- `./data` → `/app/data` (arquivos XML)
- `./bancos_duckdb` → `/app/bancos_duckdb` (bancos de dados)
- `./templates` → `/app/templates` (templates HTML)

## ⚡ Performance

### Recursos Recomendados:
- **CPU**: 4+ cores
- **RAM**: 8GB+
- **Disco**: 10GB+ livres

### Otimizações:
- Use SSD para melhor performance
- Aumente memória do Docker se necessário
- Para processamento pesado, considere usar `docker-compose up processor`

## 🐛 Troubleshooting

### Erro de permissão (Linux):
```bash
sudo chown -R $USER:$USER ./data ./bancos_duckdb
```

### Container não inicia:
```bash
# Ver logs detalhados
docker-compose logs app

# Reconstruir sem cache
docker-compose build --no-cache
```

### Porta já em uso:
```bash
# Mudar porta no docker-compose.yml
ports:
  - "5001:5000"  # Usar porta 5001
```

## 🔄 Atualizações

Para atualizar o sistema:
```bash
# Parar serviços
docker-compose down

# Atualizar código
git pull

# Reconstruir e executar
docker-compose up --build
```

## 📈 Monitoramento

### Ver uso de recursos:
```bash
docker stats
```

### Verificar saúde do container:
```bash
docker-compose ps
```

## 🎯 Vantagens do Docker

✅ **Isolamento**: Não interfere com outros projetos  
✅ **Portabilidade**: Funciona em qualquer sistema  
✅ **Dependências**: Tudo configurado automaticamente  
✅ **Escalabilidade**: Fácil de escalar horizontalmente  
✅ **Backup**: Volumes persistentes para dados  
✅ **Deploy**: Pronto para produção  

## 🚀 Deploy em Produção

Para deploy em servidor:

1. **Configure variáveis de ambiente**:
```bash
export FLASK_ENV=production
export FLASK_DEBUG=0
```

2. **Use um proxy reverso** (Nginx):
```nginx
server {
    listen 80;
    location / {
        proxy_pass http://localhost:5000;
    }
}
```

3. **Configure SSL** com Let's Encrypt

4. **Monitore logs**:
```bash
docker-compose logs -f > app.log
```
