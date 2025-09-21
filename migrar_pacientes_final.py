#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
MIGRAR PACIENTES FINAL
Migra pacientes do SQLite para DuckDB
"""

import duckdb
import pandas as pd
import sqlite3
import os
from datetime import datetime

def migrar_pacientes():
    """Migra pacientes do SQLite para DuckDB."""
    
    # Caminhos dos bancos
    banco_sqlite = 'bancos_duckdb/pacientes_ultra_novo.db'
    banco_duckdb = 'bancos_duckdb/sistema_principal.db'
    
    print("MIGRANDO PACIENTES DO SQLITE PARA DUCKDB")
    print("=" * 50)
    
    try:
        # Conectar ao SQLite
        print("Conectando ao SQLite...")
        conn_sqlite = sqlite3.connect(banco_sqlite)
        
        # Ler pacientes
        print("Lendo pacientes do SQLite...")
        df_pacientes = pd.read_sql_query("SELECT * FROM pacientes_ultra", conn_sqlite)
        print(f"Total de pacientes lidos: {len(df_pacientes):,}")
        
        conn_sqlite.close()
        
        # Conectar ao DuckDB
        print("Conectando ao DuckDB...")
        conn_duckdb = duckdb.connect(banco_duckdb)
        
        # Adicionar coordenadas dos municípios
        print("Adicionando coordenadas...")
        try:
            municipios_df = conn_duckdb.execute("SELECT codigo_ibge, latitude, longitude FROM municipios").df()
            # Converter tipos para compatibilidade
            df_pacientes['cod_municipio'] = df_pacientes['cod_municipio'].astype(str)
            municipios_df['codigo_ibge'] = municipios_df['codigo_ibge'].astype(str)
            
            df_pacientes = df_pacientes.merge(
                municipios_df,
                left_on='cod_municipio',
                right_on='codigo_ibge',
                how='left'
            )
        except Exception as e:
            print(f"Erro ao adicionar coordenadas: {e}")
            # Se der erro, adicionar colunas vazias
            df_pacientes['latitude'] = None
            df_pacientes['longitude'] = None
        
        # Mapeamento CID-10 para especialidades
        cid_especialidade_map = {
            'A': 'Infectologia', 'B': 'Infectologia', 'C': 'Oncologia', 'D': 'Hematologia',
            'E': 'Endocrinologia', 'F': 'Psiquiatria', 'G': 'Neurologia', 'H': 'Oftalmologia',
            'I': 'Cardiologia', 'J': 'Pneumologia', 'K': 'Gastroenterologia', 'L': 'Dermatologia',
            'M': 'Reumatologia', 'N': 'Urologia', 'O': 'Ginecologia', 'P': 'Pediatria',
            'Q': 'Cirurgia Geral', 'R': 'Clínica Geral', 'S': 'Ortopedia', 'T': 'Cirurgia Geral',
            'U': 'Clínica Geral', 'V': 'Cirurgia Geral', 'W': 'Cirurgia Geral', 'X': 'Cirurgia Geral',
            'Y': 'Cirurgia Geral', 'Z': 'Clínica Geral'
        }
        
        # Preparar dados
        print("Preparando dados...")
        
        # Verificar ID máximo existente no DuckDB
        max_id = conn_duckdb.execute("SELECT COALESCE(MAX(id), 0) FROM pessoas").fetchone()[0]
        print(f"ID máximo existente: {max_id}")
        
        # Usar IDs únicos começando do máximo + 1
        df_pacientes['id'] = range(max_id + 1, max_id + 1 + len(df_pacientes))
        df_pacientes['tipo'] = 'PACIENTE'
        df_pacientes['data_criacao'] = datetime.now()
        df_pacientes['especialidade_necessaria'] = df_pacientes['cid_10'].apply(
            lambda x: cid_especialidade_map.get(x[0].upper(), 'Clínica Geral') 
            if x and len(x) > 0 else 'Clínica Geral'
        )
        
        # Inserir no DuckDB
        print("Inserindo no DuckDB...")
        conn_duckdb.execute("""
            INSERT INTO pessoas (
                id, codigo, tipo, nome_completo, cpf, genero, cod_municipio, bairro,
                latitude, longitude, convenio, cid_10, especialidade_necessaria, data_criacao
            ) SELECT 
                id, codigo, tipo, nome_completo, cpf, genero, cod_municipio, bairro,
                latitude, longitude, convenio, cid_10, especialidade_necessaria, data_criacao
            FROM df_pacientes
        """)
        
        # Verificar resultado
        total_pessoas = conn_duckdb.execute("SELECT COUNT(*) FROM pessoas").fetchone()[0]
        pacientes_count = conn_duckdb.execute("SELECT COUNT(*) FROM pessoas WHERE tipo = 'PACIENTE'").fetchone()[0]
        
        print(f"OK! {pacientes_count:,} pacientes migrados!")
        print(f"Total de pessoas no DuckDB: {total_pessoas:,}")
        
        conn_duckdb.close()
        
        print("MIGRACAO CONCLUIDA COM SUCESSO!")
        return True
        
    except Exception as e:
        print(f"ERRO na migracao: {e}")
        return False

if __name__ == "__main__":
    migrar_pacientes()
