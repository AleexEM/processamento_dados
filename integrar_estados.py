#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script para integrar estados.csv com o DuckDB
"""

import duckdb
import pandas as pd
import os
from datetime import datetime

def integrar_estados():
    """Integra estados.csv com o DuckDB."""
    
    banco_duckdb = 'pacientes_duckdb.db'
    arquivo_estados = 'data/estados.csv'
    
    if not os.path.exists(banco_duckdb):
        print(f"❌ Banco DuckDB não encontrado: {banco_duckdb}")
        return
    
    if not os.path.exists(arquivo_estados):
        print(f"❌ Arquivo de estados não encontrado: {arquivo_estados}")
        return
    
    print("🚀 INTEGRANDO ESTADOS COM DUCKDB")
    print("=" * 50)
    
    inicio = datetime.now()
    
    try:
        # Conectar ao DuckDB
        conn = duckdb.connect(banco_duckdb)
        print(f"✅ Conectado ao DuckDB: {banco_duckdb}")
        
        # Ler arquivo de estados
        print("📤 Lendo arquivo de estados...")
        df_estados = pd.read_csv(arquivo_estados)
        print(f"✅ Estados lidos: {len(df_estados)}")
        
        # Criar tabela de estados
        print("🔧 Criando tabela de estados...")
        conn.execute('DROP TABLE IF EXISTS estados')
        conn.execute('''
            CREATE TABLE estados (
                codigo_uf VARCHAR,
                uf VARCHAR,
                nome VARCHAR,
                latitude DOUBLE,
                longitude DOUBLE,
                regiao VARCHAR
            )
        ''')
        
        # Inserir dados dos estados
        print("📥 Inserindo estados no DuckDB...")
        conn.execute("INSERT INTO estados SELECT * FROM df_estados")
        
        # Criar índice para performance
        print("🔧 Criando índices...")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_estados_codigo ON estados(codigo_uf)")
        
        # Verificar integração
        print("🔍 Verificando integração...")
        
        # Contar estados
        resultado = conn.execute("SELECT COUNT(*) FROM estados").fetchone()
        total_estados = resultado[0]
        print(f"✅ Estados no banco: {total_estados}")
        
        # Exemplo de estados
        print("\n📊 Estados integrados:")
        resultado = conn.execute("""
            SELECT codigo_uf, uf, nome, regiao
            FROM estados 
            ORDER BY codigo_uf
        """).fetchall()
        
        for codigo, uf, nome, regiao in resultado:
            print(f"  {codigo} - {uf} - {nome} ({regiao})")
        
        fim = datetime.now()
        tempo_total = (fim - inicio).total_seconds()
        
        print("\n" + "=" * 50)
        print("🎉 INTEGRAÇÃO DE ESTADOS CONCLUÍDA!")
        print(f"⏱️ Tempo total: {tempo_total:.1f} segundos")
        print(f"🏛️ Estados integrados: {total_estados}")
        print("=" * 50)
        
        # Fechar conexão
        conn.close()
        
    except Exception as e:
        print(f"❌ Erro durante integração: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    integrar_estados()



