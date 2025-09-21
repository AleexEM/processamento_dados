#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Migração final SQLite → DuckDB
Usa pandas para máxima eficiência
"""

import sqlite3
import duckdb
import pandas as pd
import os
import sys
from datetime import datetime

def migrar_final():
    """Migração final usando pandas."""
    
    banco_sqlite = 'pacientes_ultra.db'
    banco_duckdb = 'pacientes_duckdb.db'
    
    if not os.path.exists(banco_sqlite):
        print(f"❌ Banco SQLite não encontrado: {banco_sqlite}")
        return
    
    print("🚀 MIGRAÇÃO FINAL SQLITE → DUCKDB")
    print("⚡ Usando pandas para máxima eficiência")
    print("=" * 50)
    
    inicio = datetime.now()
    
    try:
        # Conectar ao SQLite
        conn_sqlite = sqlite3.connect(banco_sqlite)
        
        # Contar registros
        cursor_sqlite = conn_sqlite.cursor()
        cursor_sqlite.execute("SELECT COUNT(*) FROM pacientes_ultra")
        total_registros = cursor_sqlite.fetchone()[0]
        print(f"📊 Total de registros: {total_registros:,}")
        
        # Ler dados do SQLite usando pandas
        print("📤 Lendo dados do SQLite...")
        df = pd.read_sql_query("""
            SELECT id, codigo, cpf, nome_completo, genero, cod_municipio, 
                   bairro, convenio, cid_10
            FROM pacientes_ultra
        """, conn_sqlite)
        
        print(f"✅ Dados lidos: {len(df):,} registros")
        
        # Conectar ao DuckDB
        conn_duckdb = duckdb.connect(banco_duckdb)
        
        # Criar tabela no DuckDB
        print("🔧 Criando tabela no DuckDB...")
        conn_duckdb.execute('DROP TABLE IF EXISTS pacientes_duckdb')
        conn_duckdb.execute('''
            CREATE TABLE pacientes_duckdb (
                id INTEGER,
                codigo VARCHAR,
                cpf VARCHAR,
                nome_completo VARCHAR,
                genero VARCHAR,
                cod_municipio VARCHAR,
                bairro VARCHAR,
                convenio VARCHAR,
                cid_10 VARCHAR
            )
        ''')
        
        # Inserir dados no DuckDB
        print("📥 Inserindo dados no DuckDB...")
        conn_duckdb.execute("INSERT INTO pacientes_duckdb SELECT id, codigo, cpf, nome_completo, genero, cod_municipio, bairro, convenio, cid_10 FROM df")
        
        # Criar índices
        print("🔧 Criando índices...")
        indices = [
            "CREATE INDEX IF NOT EXISTS idx_codigo ON pacientes_duckdb(codigo)",
            "CREATE INDEX IF NOT EXISTS idx_cpf ON pacientes_duckdb(cpf)",
            "CREATE INDEX IF NOT EXISTS idx_nome ON pacientes_duckdb(nome_completo)",
            "CREATE INDEX IF NOT EXISTS idx_genero ON pacientes_duckdb(genero)",
            "CREATE INDEX IF NOT EXISTS idx_municipio ON pacientes_duckdb(cod_municipio)",
            "CREATE INDEX IF NOT EXISTS idx_cid10 ON pacientes_duckdb(cid_10)"
        ]
        
        for indice in indices:
            conn_duckdb.execute(indice)
        
        # Verificar migração
        resultado = conn_duckdb.execute("SELECT COUNT(*) FROM pacientes_duckdb").fetchone()
        total_duckdb = resultado[0]
        
        fim = datetime.now()
        tempo_total = (fim - inicio).total_seconds()
        
        print("\n" + "=" * 50)
        print("🎉 MIGRAÇÃO CONCLUÍDA!")
        print(f"⏱️ Tempo total: {tempo_total:.1f} segundos")
        print(f"📊 Registros migrados: {total_duckdb:,}")
        print(f"💾 Banco DuckDB: {banco_duckdb}")
        print("=" * 50)
        
        # Fechar conexões
        conn_sqlite.close()
        conn_duckdb.close()
        
    except Exception as e:
        print(f"❌ Erro durante migração: {e}")
        import traceback
        traceback.print_exc()

def main():
    """Função principal."""
    migrar_final()

if __name__ == "__main__":
    main()
