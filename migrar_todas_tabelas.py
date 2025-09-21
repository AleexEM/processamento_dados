#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script para migrar todas as tabelas da pasta data para o DuckDB
"""

import duckdb
import pandas as pd
import os
from datetime import datetime

def migrar_todas_tabelas():
    """Migra todas as tabelas da pasta data para o DuckDB."""
    
    banco_duckdb = 'pacientes_duckdb.db'
    
    if not os.path.exists(banco_duckdb):
        print(f"❌ Banco DuckDB não encontrado: {banco_duckdb}")
        return
    
    print("🚀 Iniciando migração de todas as tabelas...")
    print("=" * 60)
    
    inicio = datetime.now()
    
    try:
        conn = duckdb.connect(banco_duckdb)
        print(f"✅ Conectado ao DuckDB: {banco_duckdb}")
        
        # 1. Migrar ESTADOS
        print("\n📊 Migrando tabela de ESTADOS...")
        if os.path.exists('data/estados.csv'):
            df_estados = pd.read_csv('data/estados.csv')
            print(f"  📤 Lidos {len(df_estados):,} estados")
            
            # Criar tabela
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
            
            # Inserir dados
            conn.execute("INSERT INTO estados SELECT * FROM df_estados")
            print("  ✅ Estados migrados com sucesso!")
        else:
            print("  ❌ Arquivo estados.csv não encontrado")
        
        # 2. Migrar HOSPITAIS
        print("\n🏥 Migrando tabela de HOSPITAIS...")
        if os.path.exists('data/hospitais.csv'):
            df_hospitais = pd.read_csv('data/hospitais.csv')
            print(f"  📤 Lidos {len(df_hospitais):,} hospitais")
            
            # Criar tabela
            conn.execute('DROP TABLE IF EXISTS hospitais')
            conn.execute('''
                CREATE TABLE hospitais (
                    codigo VARCHAR,
                    nome VARCHAR,
                    cidade VARCHAR,
                    bairro VARCHAR,
                    especialidades VARCHAR,
                    leitos_totais INTEGER
                )
            ''')
            
            # Inserir dados
            conn.execute("INSERT INTO hospitais SELECT * FROM df_hospitais")
            print("  ✅ Hospitais migrados com sucesso!")
        else:
            print("  ❌ Arquivo hospitais.csv não encontrado")
        
        # 3. Migrar MÉDICOS
        print("\n👨‍⚕️ Migrando tabela de MÉDICOS...")
        if os.path.exists('data/medicos.csv'):
            df_medicos = pd.read_csv('data/medicos.csv')
            print(f"  📤 Lidos {len(df_medicos):,} médicos")
            
            # Criar tabela
            conn.execute('DROP TABLE IF EXISTS medicos')
            conn.execute('''
                CREATE TABLE medicos (
                    codigo VARCHAR,
                    nome_completo VARCHAR,
                    especialidade VARCHAR,
                    cidade VARCHAR
                )
            ''')
            
            # Inserir dados
            conn.execute("INSERT INTO medicos SELECT * FROM df_medicos")
            print("  ✅ Médicos migrados com sucesso!")
        else:
            print("  ❌ Arquivo medicos.csv não encontrado")
        
        # 4. Migrar CID-10 (Excel)
        print("\n📋 Migrando tabela CID-10...")
        if os.path.exists('data/tabela CID-10.xlsx'):
            try:
                df_cid10 = pd.read_excel('data/tabela CID-10.xlsx')
                print(f"  📤 Lidos {len(df_cid10):,} códigos CID-10")
                
                # Criar tabela
                conn.execute('DROP TABLE IF EXISTS cid10')
                
                # Verificar colunas do Excel
                print(f"  📋 Colunas encontradas: {list(df_cid10.columns)}")
                
                # Criar tabela baseada nas colunas encontradas
                colunas_sql = []
                for col in df_cid10.columns:
                    # Limpar nome da coluna para SQL (remover hífens e caracteres especiais)
                    col_clean = col.replace('-', '_').replace(' ', '_').replace('(', '').replace(')', '')
                    
                    if df_cid10[col].dtype == 'object':
                        colunas_sql.append(f'"{col}" VARCHAR')
                    elif df_cid10[col].dtype in ['int64', 'int32']:
                        colunas_sql.append(f'"{col}" INTEGER')
                    elif df_cid10[col].dtype in ['float64', 'float32']:
                        colunas_sql.append(f'"{col}" DOUBLE')
                    else:
                        colunas_sql.append(f'"{col}" VARCHAR')
                
                create_sql = f"CREATE TABLE cid10 ({', '.join(colunas_sql)})"
                conn.execute(create_sql)
                
                # Inserir dados
                conn.execute("INSERT INTO cid10 SELECT * FROM df_cid10")
                print("  ✅ CID-10 migrado com sucesso!")
                
            except Exception as e:
                print(f"  ❌ Erro ao migrar CID-10: {e}")
        else:
            print("  ❌ Arquivo tabela CID-10.xlsx não encontrado")
        
        # Criar índices para performance
        print("\n🔧 Criando índices...")
        indices = [
            "CREATE INDEX IF NOT EXISTS idx_estados_uf ON estados(codigo_uf)",
            "CREATE INDEX IF NOT EXISTS idx_hospitais_codigo ON hospitais(codigo)",
            "CREATE INDEX IF NOT EXISTS idx_hospitais_cidade ON hospitais(cidade)",
            "CREATE INDEX IF NOT EXISTS idx_medicos_codigo ON medicos(codigo)",
            "CREATE INDEX IF NOT EXISTS idx_medicos_cidade ON medicos(cidade)",
            "CREATE INDEX IF NOT EXISTS idx_medicos_especialidade ON medicos(especialidade)"
        ]
        
        for indice in indices:
            try:
                conn.execute(indice)
                print(f"  ✅ {indice.split()[-1]}")
            except Exception as e:
                print(f"  ⚠️ Erro no índice {indice.split()[-1]}: {e}")
        
        # Verificar migração
        print("\n🔍 Verificando migração...")
        tabelas = conn.execute("""
            SELECT table_name 
            FROM information_schema.tables 
            WHERE table_schema = 'main'
        """).fetchall()
        
        print("📋 Tabelas no DuckDB:")
        for tabela in tabelas:
            nome_tabela = tabela[0]
            count = conn.execute(f"SELECT COUNT(*) FROM {nome_tabela}").fetchone()[0]
            print(f"  - {nome_tabela}: {count:,} registros")
        
        fim = datetime.now()
        tempo_total = (fim - inicio).total_seconds()
        
        print("\n" + "=" * 60)
        print("🎉 MIGRAÇÃO CONCLUÍDA!")
        print(f"⏱️ Tempo total: {tempo_total:.1f} segundos")
        print("=" * 60)
        
        conn.close()
        
    except Exception as e:
        print(f"❌ Erro na migração: {e}")

if __name__ == "__main__":
    migrar_todas_tabelas()
