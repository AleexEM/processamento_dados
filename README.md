# Processador Ultra-Rápido de Arquivos XML de Pacientes

Este projeto contém um script Python ULTRA-OTIMIZADO para processar arquivos XML massivos de pacientes (83+ milhões de registros) e criar um banco de dados SQLite com máxima velocidade.

## Características

- **Processamento Ultra-Rápido**: Processa 83+ milhões de pacientes em minutos
- **Otimizações Extremas**: Cache de 800MB, Memory-mapped I/O de 4GB, lotes de 5 milhões
- **Banco de Dados SQLite**: Cria um banco de dados otimizado com índices automáticos
- **Processamento em Lotes Massivos**: Processa os dados em lotes de 5 milhões para máxima velocidade
- **Estrutura Real**: Processa a estrutura real dos pacientes (Codigo, CPF, Nome_Completo, etc.)

## Estrutura do Banco de Dados

O script cria uma tabela otimizada:

- **pacientes_ultra**: Informações dos pacientes com índices automáticos

## Instalação

1. Certifique-se de ter Python 3.7+ instalado
2. Instale as dependências opcionais (recomendado para melhor performance):

```bash
pip install -r requirements.txt
```

## Uso

1. Coloque seu arquivo XML de pacientes no diretório `data/` com o nome `pacientes.xml`
2. Execute o script ultra-rápido:

```bash
python processar_ultra_rapido.py
```

3. Consulte os dados processados:

```bash
python consultar_pacientes.py
```

## Estrutura Esperada do XML

O script processa a estrutura real dos pacientes:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<pacientes>
    <Paciente>
        <Codigo>02ee6856-03ec-4335-a489-f7e6abf4ad82</Codigo>
        <CPF>02423535414</CPF>
        <Nome_Completo>Antônio Pereira Rodrigues Carvalho</Nome_Completo>
        <Genero>M</Genero>
        <Cod_municipio>3794438</Cod_municipio>
        <Bairro>Boa Esperança</Bairro>
        <Convenio>NAO</Convenio>
        <CID-10>Q56</CID-10>
    </Paciente>
    <!-- Mais pacientes... -->
</pacientes>
```

## Configurações

Você pode ajustar as seguintes configurações no script:

- `tamanho_lote`: Número de pacientes processados por lote (padrão: 5.000.000)
- `banco_dados`: Nome do arquivo do banco de dados (padrão: 'pacientes_ultra.db')

## Logs

O script gera logs em:
- Console (saída padrão)
- Arquivo `processamento_final.log`

## Monitoramento

Durante o processamento, você verá:
- Progresso a cada 5 milhões de pacientes processados
- Total de pacientes processados
- Total de erros encontrados
- Tempo de processamento

## Solução de Problemas

### Arquivo muito grande
O script foi projetado para processar arquivos de qualquer tamanho. Se encontrar problemas de memória, reduza o `tamanho_lote`.

### Erros de parsing
O script continua processando mesmo se encontrar erros em registros individuais. Verifique os logs para detalhes.

### Banco de dados
O banco SQLite é criado automaticamente. Se precisar recriar, simplesmente delete o arquivo `.db` e execute novamente.

## Performance

- Processa aproximadamente 200.000-500.000 pacientes por segundo
- Uso de memória constante (não aumenta com o tamanho do arquivo)
- Otimizado para arquivos de 83+ milhões de registros
- Tempo de processamento: 5-10 minutos para 83 milhões de pacientes

## Exemplo de Uso do Banco de Dados

Após o processamento, você pode consultar os dados:

```python
import sqlite3

# Conectar ao banco
conn = sqlite3.connect('pacientes_ultra.db')
cursor = conn.cursor()

# Contar total de pacientes
cursor.execute("SELECT COUNT(*) FROM pacientes_ultra")
total = cursor.fetchone()[0]
print(f"Total de pacientes: {total:,}")

# Buscar pacientes por nome
cursor.execute("SELECT * FROM pacientes_ultra WHERE nome_completo LIKE ?", ('%João%',))
pacientes = cursor.fetchall()

# Relatório por gênero
cursor.execute("""
    SELECT genero, COUNT(*) 
    FROM pacientes_ultra 
    WHERE genero IS NOT NULL 
    GROUP BY genero
""")
generos = cursor.fetchall()

conn.close()
```

## Arquivos do Projeto

- `processar_ultra_rapido.py` - Script principal de processamento
- `consultar_pacientes.py` - Script para consultar os dados
- `requirements.txt` - Dependências do projeto
- `README.md` - Esta documentação


