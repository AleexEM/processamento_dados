#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script para migrar dados do SQLite para DuckDB
DuckDB é muito mais rápido para análises e consultas complexas
"""

import sqlite3
import duckdb
import os
import sys
from datetime import datetime

class MigradorDuckDB:
    """Migra dados do SQLite para DuckDB."""
    
    def __init__(self, banco_sqlite: str, banco_duckdb: str = 'pacientes_duckdb.db'):
        self.banco_sqlite = banco_sqlite
        self.banco_duckdb = banco_duckdb
        self.conn_sqlite = None
        self.conn_duckdb = None
        
    def conectar_bancos(self):
        """Conecta aos bancos SQLite e DuckDB."""
        try:
            # Conectar ao SQLite
            self.conn_sqlite = sqlite3.connect(self.banco_sqlite)
            print(f"✅ Conectado ao SQLite: {self.banco_sqlite}")
            
            # Conectar ao DuckDB
            self.conn_duckdb = duckdb.connect(self.banco_duckdb)
            print(f"✅ Conectado ao DuckDB: {self.banco_duckdb}")
            
        except Exception as e:
            print(f"❌ Erro ao conectar: {e}")
            raise
    
    def migrar_dados(self):
        """Migra todos os dados do SQLite para DuckDB."""
        if not os.path.exists(self.banco_sqlite):
            print(f"❌ Banco SQLite não encontrado: {self.banco_sqlite}")
            return
        
        print(f"🚀 Iniciando migração para DuckDB...")
        print("=" * 50)
        
        inicio = datetime.now()
        
        try:
            # Criar tabela no DuckDB
            self.conn_duckdb.execute('''
                CREATE TABLE IF NOT EXISTS pacientes_duckdb (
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
            
            # Contar registros no SQLite
            cursor_sqlite = self.conn_sqlite.cursor()
            cursor_sqlite.execute("SELECT COUNT(*) FROM pacientes_ultra")
            total_registros = cursor_sqlite.fetchone()[0]
            
            print(f"📊 Total de registros para migrar: {total_registros:,}")
            
            # Migrar dados em lotes
            tamanho_lote = 1000000  # 1 milhão por lote
            offset = 0
            registros_migrados = 0
            
            while offset < total_registros:
                print(f"🔄 Migrando lote {offset:,} - {min(offset + tamanho_lote, total_registros):,}...")
                
                # Buscar dados do SQLite
                cursor_sqlite.execute(f'''
                    SELECT id, codigo, cpf, nome_completo, genero, cod_municipio, 
                           bairro, convenio, cid_10
                    FROM pacientes_ultra 
                    LIMIT {tamanho_lote} OFFSET {offset}
                ''')
                
                dados = cursor_sqlite.fetchall()
                
                if not dados:
                    break
                
                # Inserir no DuckDB
                self.conn_duckdb.executemany('''
                    INSERT INTO pacientes_duckdb 
                    (id, codigo, cpf, nome_completo, genero, cod_municipio, 
                     bairro, convenio, cid_10)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', dados)
                
                registros_migrados += len(dados)
                offset += tamanho_lote
                
                print(f"   ✅ {registros_migrados:,} registros migrados")
            
            # Criar índices no DuckDB
            print("🔧 Criando índices no DuckDB...")
            indices = [
                "CREATE INDEX IF NOT EXISTS idx_codigo ON pacientes_duckdb(codigo)",
                "CREATE INDEX IF NOT EXISTS idx_cpf ON pacientes_duckdb(cpf)",
                "CREATE INDEX IF NOT EXISTS idx_nome ON pacientes_duckdb(nome_completo)",
                "CREATE INDEX IF NOT EXISTS idx_genero ON pacientes_duckdb(genero)",
                "CREATE INDEX IF NOT EXISTS idx_municipio ON pacientes_duckdb(cod_municipio)",
                "CREATE INDEX IF NOT EXISTS idx_cid10 ON pacientes_duckdb(cid_10)"
            ]
            
            for indice in indices:
                self.conn_duckdb.execute(indice)
            
            fim = datetime.now()
            tempo_total = (fim - inicio).total_seconds()
            
            print("\n" + "=" * 50)
            print("🎉 MIGRAÇÃO CONCLUÍDA!")
            print(f"⏱️ Tempo total: {tempo_total:.1f} segundos")
            print(f"📊 Registros migrados: {registros_migrados:,}")
            print(f"💾 Banco DuckDB: {self.banco_duckdb}")
            print("=" * 50)
            
        except Exception as e:
            print(f"❌ Erro durante migração: {e}")
            raise
    
    def verificar_migracao(self):
        """Verifica se a migração foi bem-sucedida."""
        try:
            # Contar registros no DuckDB
            resultado = self.conn_duckdb.execute("SELECT COUNT(*) FROM pacientes_duckdb").fetchone()
            total_duckdb = resultado[0]
            
            # Contar registros no SQLite
            cursor_sqlite = self.conn_sqlite.cursor()
            cursor_sqlite.execute("SELECT COUNT(*) FROM pacientes_ultra")
            total_sqlite = cursor_sqlite.fetchone()[0]
            
            print(f"\n📊 VERIFICAÇÃO DA MIGRAÇÃO:")
            print(f"SQLite: {total_sqlite:,} registros")
            print(f"DuckDB: {total_duckdb:,} registros")
            
            if total_sqlite == total_duckdb:
                print("✅ Migração bem-sucedida!")
            else:
                print("⚠️ Diferença no número de registros")
                
        except Exception as e:
            print(f"❌ Erro na verificação: {e}")
    
    def fechar_conexoes(self):
        """Fecha as conexões."""
        if self.conn_sqlite:
            self.conn_sqlite.close()
        if self.conn_duckdb:
            self.conn_duckdb.close()

def main():
    """Função principal."""
    banco_sqlite = 'pacientes_ultra.db'
    
    if not os.path.exists(banco_sqlite):
        print(f"❌ Banco SQLite não encontrado: {banco_sqlite}")
        print("Execute primeiro o processar_ultra_rapido.py")
        return
    
    print("🚀 MIGRADOR SQLITE → DUCKDB")
    print("⚡ DuckDB é muito mais rápido para análises")
    print()
    
    migrador = MigradorDuckDB(banco_sqlite)
    
    try:
        migrador.conectar_bancos()
        migrador.migrar_dados()
        migrador.verificar_migracao()
    except Exception as e:
        print(f"❌ Erro fatal: {e}")
        sys.exit(1)
    finally:
        migrador.fechar_conexoes()

if __name__ == "__main__":
    main()
