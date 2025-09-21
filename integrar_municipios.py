#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script para integrar municípios.csv com o DuckDB
Cria tabela de municípios e faz JOIN com pacientes
"""

import duckdb
import pandas as pd
import os
from datetime import datetime

def integrar_municipios():
    """Integra municípios.csv com o DuckDB."""
    
    banco_duckdb = 'pacientes_duckdb.db'
    arquivo_municipios = 'data/municipios.csv'
    
    if not os.path.exists(banco_duckdb):
        print(f"❌ Banco DuckDB não encontrado: {banco_duckdb}")
        return
    
    if not os.path.exists(arquivo_municipios):
        print(f"❌ Arquivo de municípios não encontrado: {arquivo_municipios}")
        return
    
    print("🚀 INTEGRANDO MUNICÍPIOS COM DUCKDB")
    print("=" * 50)
    
    inicio = datetime.now()
    
    try:
        # Conectar ao DuckDB
        conn = duckdb.connect(banco_duckdb)
        print(f"✅ Conectado ao DuckDB: {banco_duckdb}")
        
        # Ler arquivo de municípios
        print("📤 Lendo arquivo de municípios...")
        df_municipios = pd.read_csv(arquivo_municipios)
        print(f"✅ Municípios lidos: {len(df_municipios):,}")
        
        # Criar tabela de municípios
        print("🔧 Criando tabela de municípios...")
        conn.execute('DROP TABLE IF EXISTS municipios')
        conn.execute('''
            CREATE TABLE municipios (
                codigo_ibge VARCHAR,
                nome VARCHAR,
                latitude DOUBLE,
                longitude DOUBLE,
                capital INTEGER,
                codigo_uf VARCHAR,
                siafi_id VARCHAR,
                ddd VARCHAR,
                fuso_horario VARCHAR,
                populacao INTEGER
            )
        ''')
        
        # Inserir dados dos municípios
        print("📥 Inserindo municípios no DuckDB...")
        conn.execute("INSERT INTO municipios SELECT * FROM df_municipios")
        
        # Criar índice para performance
        print("🔧 Criando índices...")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_municipios_codigo ON municipios(codigo_ibge)")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_pacientes_municipio ON pacientes_duckdb(cod_municipio)")
        
        # Verificar integração
        print("🔍 Verificando integração...")
        
        # Contar municípios
        resultado = conn.execute("SELECT COUNT(*) FROM municipios").fetchone()
        total_municipios = resultado[0]
        print(f"✅ Municípios no banco: {total_municipios:,}")
        
        # Verificar quantos pacientes têm municípios válidos
        resultado = conn.execute("""
            SELECT COUNT(*) 
            FROM pacientes_duckdb p 
            INNER JOIN municipios m ON p.cod_municipio = m.codigo_ibge
        """).fetchone()
        pacientes_com_municipio = resultado[0]
        
        resultado = conn.execute("SELECT COUNT(*) FROM pacientes_duckdb").fetchone()
        total_pacientes = resultado[0]
        
        print(f"✅ Pacientes com município válido: {pacientes_com_municipio:,} de {total_pacientes:,}")
        
        # Exemplo de JOIN
        print("\n📊 Exemplo de dados integrados:")
        resultado = conn.execute("""
            SELECT p.nome_completo, p.genero, m.nome as municipio_nome, m.codigo_uf
            FROM pacientes_duckdb p 
            INNER JOIN municipios m ON p.cod_municipio = m.codigo_ibge
            LIMIT 5
        """).fetchall()
        
        for paciente in resultado:
            nome, genero, municipio, uf = paciente
            print(f"  {nome} ({genero}) - {municipio}/{uf}")
        
        fim = datetime.now()
        tempo_total = (fim - inicio).total_seconds()
        
        print("\n" + "=" * 50)
        print("🎉 INTEGRAÇÃO CONCLUÍDA!")
        print(f"⏱️ Tempo total: {tempo_total:.1f} segundos")
        print(f"🏙️ Municípios integrados: {total_municipios:,}")
        print(f"👥 Pacientes com município: {pacientes_com_municipio:,}")
        print("=" * 50)
        
        # Fechar conexão
        conn.close()
        
    except Exception as e:
        print(f"❌ Erro durante integração: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    integrar_municipios()

