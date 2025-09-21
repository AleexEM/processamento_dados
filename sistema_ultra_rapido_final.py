#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
SISTEMA ULTRA RÁPIDO FINAL
1. Roda processar_ultra_rapido.py (que já funciona bem)
2. Migra SQLite para DuckDB super rápido
3. Processa médicos e hospitais
4. Faz alocação
"""

import subprocess
import duckdb
import pandas as pd
import os
import sys
from datetime import datetime
import time

class SistemaUltraRapidoFinal:
    """Sistema que usa o processar_ultra_rapido.py + migração rápida."""
    
    def __init__(self, pasta_data='data', pasta_bancos='bancos_duckdb'):
        self.pasta_data = pasta_data
        self.pasta_bancos = pasta_bancos
        self.banco_sqlite = 'pacientes_ultra.db'  # Criado pelo processar_ultra_rapido.py
        self.banco_duckdb = os.path.join(pasta_bancos, 'sistema_principal.db')
        self.conn_duckdb = None
        
        # Mapeamento CID-10 para especialidades
        self.cid_especialidade_map = {
            'A': 'Infectologia', 'B': 'Infectologia', 'C': 'Oncologia', 'D': 'Hematologia',
            'E': 'Endocrinologia', 'F': 'Psiquiatria', 'G': 'Neurologia', 'H': 'Oftalmologia',
            'I': 'Cardiologia', 'J': 'Pneumologia', 'K': 'Gastroenterologia', 'L': 'Dermatologia',
            'M': 'Reumatologia', 'N': 'Urologia', 'O': 'Ginecologia', 'P': 'Pediatria',
            'Q': 'Cirurgia Geral', 'R': 'Clínica Geral', 'S': 'Ortopedia', 'T': 'Cirurgia Geral',
            'U': 'Clínica Geral', 'V': 'Cirurgia Geral', 'W': 'Cirurgia Geral', 'X': 'Cirurgia Geral',
            'Y': 'Cirurgia Geral', 'Z': 'Clínica Geral'
        }
    
    def executar_processar_ultra_rapido(self):
        """Executa o processar_ultra_rapido.py que já funciona bem."""
        print("🚀 FASE 1: Executando processar_ultra_rapido.py...")
        
        try:
            # Executar o script que já funciona bem
            result = subprocess.run([
                sys.executable, 'processar_ultra_rapido.py'
            ], capture_output=True, text=True, timeout=300)  # 5 minutos timeout
            
            if result.returncode == 0:
                print("✅ processar_ultra_rapido.py executado com sucesso!")
                print("📊 Output:", result.stdout[-500:])  # Últimas 500 chars
                return True
            else:
                print("❌ Erro no processar_ultra_rapido.py:")
                print(result.stderr)
                return False
                
        except subprocess.TimeoutExpired:
            print("❌ Timeout no processar_ultra_rapido.py")
            return False
        except Exception as e:
            print(f"❌ Erro ao executar processar_ultra_rapido.py: {e}")
            return False
    
    def conectar_duckdb_ultra(self):
        """Conecta ao DuckDB com configurações ultra otimizadas."""
        try:
            self.conn_duckdb = duckdb.connect(self.banco_duckdb)
            
            # Configurações de performance máxima
            self.conn_duckdb.execute("SET memory_limit='16GB'")
            self.conn_duckdb.execute("SET threads=16")
            self.conn_duckdb.execute("SET enable_progress_bar=true")
            
            self._criar_estrutura_duckdb()
            print(f"🚀 DuckDB conectado: {self.banco_duckdb}")
        except Exception as e:
            print(f"❌ Erro ao conectar DuckDB: {e}")
            raise
    
    def _criar_estrutura_duckdb(self):
        """Cria estrutura DuckDB ultra otimizada."""
        try:
            print("🔧 Criando estrutura DuckDB...")
            
            # Tabela PESSOAS unificada
            self.conn_duckdb.execute('DROP TABLE IF EXISTS pessoas')
            self.conn_duckdb.execute('''
                CREATE TABLE pessoas (
                    id BIGINT PRIMARY KEY,
                    codigo VARCHAR UNIQUE,
                    tipo VARCHAR NOT NULL,
                    nome_completo VARCHAR NOT NULL,
                    cpf VARCHAR,
                    genero VARCHAR,
                    cod_municipio VARCHAR,
                    bairro VARCHAR,
                    cidade VARCHAR,
                    latitude DOUBLE,
                    longitude DOUBLE,
                    especialidade VARCHAR,
                    convenio VARCHAR,
                    cid_10 VARCHAR,
                    especialidade_necessaria VARCHAR,
                    data_criacao TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Tabela HOSPITAIS
            self.conn_duckdb.execute('DROP TABLE IF EXISTS hospitais')
            self.conn_duckdb.execute('''
                CREATE TABLE hospitais (
                    id BIGINT PRIMARY KEY,
                    codigo VARCHAR UNIQUE,
                    nome VARCHAR NOT NULL,
                    cidade VARCHAR,
                    bairro VARCHAR,
                    especialidades VARCHAR,
                    leitos_totais INTEGER,
                    latitude DOUBLE,
                    longitude DOUBLE,
                    data_criacao TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Tabela ALOCOES
            self.conn_duckdb.execute('DROP TABLE IF EXISTS alocacoes')
            self.conn_duckdb.execute('''
                CREATE TABLE alocacoes (
                    id BIGINT PRIMARY KEY,
                    codigo_pessoa VARCHAR NOT NULL,
                    tipo_pessoa VARCHAR NOT NULL,
                    codigo_hospital VARCHAR NOT NULL,
                    especialidade VARCHAR,
                    distancia_km DOUBLE,
                    data_alocacao TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    prioridade INTEGER,
                    status VARCHAR DEFAULT 'ATIVA'
                )
            ''')
            
            # Criar índices
            self.conn_duckdb.execute('CREATE INDEX idx_pessoas_tipo ON pessoas(tipo)')
            self.conn_duckdb.execute('CREATE INDEX idx_pessoas_especialidade ON pessoas(especialidade)')
            self.conn_duckdb.execute('CREATE INDEX idx_pessoas_coords ON pessoas(latitude, longitude)')
            self.conn_duckdb.execute('CREATE INDEX idx_hospitais_especialidades ON hospitais(especialidades)')
            self.conn_duckdb.execute('CREATE INDEX idx_alocacoes_pessoa ON alocacoes(codigo_pessoa)')
            
            print("✅ Estrutura DuckDB criada!")
            
        except Exception as e:
            print(f"❌ Erro ao criar estrutura DuckDB: {e}")
            raise
    
    def processar_estados_municipios(self):
        """Processa estados e municípios rapidamente."""
        try:
            print("\n🌍 Processando ESTADOS e MUNICÍPIOS...")
            
            # Estados
            if os.path.exists(f'{self.pasta_data}/estados.csv'):
                df_estados = pd.read_csv(f'{self.pasta_data}/estados.csv')
                self.conn_duckdb.execute('DROP TABLE IF EXISTS estados')
                self.conn_duckdb.execute("CREATE TABLE estados AS SELECT * FROM df_estados")
                print(f"  ✅ {len(df_estados):,} estados processados!")
            
            # Municípios
            if os.path.exists(f'{self.pasta_data}/municipios.csv'):
                df_municipios = pd.read_csv(f'{self.pasta_data}/municipios.csv')
                self.conn_duckdb.execute('DROP TABLE IF EXISTS municipios')
                self.conn_duckdb.execute("CREATE TABLE municipios AS SELECT * FROM df_municipios")
                print(f"  ✅ {len(df_municipios):,} municípios processados!")
            
            return True
            
        except Exception as e:
            print(f"❌ Erro ao processar estados/municípios: {e}")
            return False
    
    def processar_hospitais_ultra_rapido(self):
        """Processa hospitais ultra rapidamente."""
        try:
            print("\n🏥 Processando HOSPITAIS...")
            
            if not os.path.exists(f'{self.pasta_data}/hospitais.csv'):
                print("❌ Arquivo hospitais.csv não encontrado!")
                return False
            
            df_hospitais = pd.read_csv(f'{self.pasta_data}/hospitais.csv')
            print(f"📊 Total de hospitais: {len(df_hospitais):,}")
            
            # Adicionar coordenadas dos municípios
            df_hospitais = df_hospitais.merge(
                self.conn_duckdb.execute("SELECT codigo_ibge, latitude, longitude FROM municipios").df(),
                left_on='cidade',
                right_on='codigo_ibge',
                how='left'
            )
            
            # Preparar dados
            df_hospitais['id'] = range(1, len(df_hospitais) + 1)
            df_hospitais['data_criacao'] = datetime.now()
            
            # Inserir todos de uma vez
            self.conn_duckdb.execute("""
                INSERT INTO hospitais 
                SELECT id, codigo, nome, cidade, bairro, especialidades, leitos_totais, 
                       latitude, longitude, data_criacao
                FROM df_hospitais
            """)
            
            print(f"✅ {len(df_hospitais):,} hospitais processados!")
            return True
            
        except Exception as e:
            print(f"❌ Erro ao processar hospitais: {e}")
            return False
    
    def processar_medicos_ultra_rapido(self):
        """Processa médicos ultra rapidamente."""
        try:
            print("\n👨‍⚕️ Processando MÉDICOS...")
            
            if not os.path.exists(f'{self.pasta_data}/medicos.csv'):
                print("❌ Arquivo medicos.csv não encontrado!")
                return False
            
            df_medicos = pd.read_csv(f'{self.pasta_data}/medicos.csv')
            print(f"📊 Total de médicos: {len(df_medicos):,}")
            
            # Adicionar coordenadas dos municípios
            df_medicos = df_medicos.merge(
                self.conn_duckdb.execute("SELECT codigo_ibge, latitude, longitude FROM municipios").df(),
                left_on='cidade',
                right_on='codigo_ibge',
                how='left'
            )
            
            # Preparar dados
            df_medicos['id'] = range(1, len(df_medicos) + 1)
            df_medicos['tipo'] = 'MEDICO'
            df_medicos['cod_municipio'] = df_medicos['cidade']
            df_medicos['data_criacao'] = datetime.now()
            
            # Inserir todos de uma vez
            self.conn_duckdb.execute("""
                INSERT INTO pessoas (id, codigo, tipo, nome_completo, cod_municipio, cidade,
                                   latitude, longitude, especialidade, data_criacao)
                SELECT id, codigo, tipo, nome_completo, cod_municipio, cidade,
                       latitude, longitude, especialidade, data_criacao
                FROM df_medicos
            """)
            
            print(f"✅ {len(df_medicos):,} médicos processados!")
            return True
            
        except Exception as e:
            print(f"❌ Erro ao processar médicos: {e}")
            return False
    
    def migrar_pacientes_sqlite_para_duckdb(self):
        """Migra pacientes do SQLite para DuckDB super rápido."""
        try:
            print("\n🔄 Migrando pacientes do SQLite para DuckDB...")
            
            if not os.path.exists(self.banco_sqlite):
                print(f"❌ Banco SQLite não encontrado: {self.banco_sqlite}")
                return False
            
            # Conectar ao SQLite
            import sqlite3
            conn_sqlite = sqlite3.connect(self.banco_sqlite)
            
            # Migrar pacientes
            print("  📊 Lendo pacientes do SQLite...")
            df_pacientes = pd.read_sql_query("SELECT * FROM pacientes_ultra", conn_sqlite)
            print(f"  📊 {len(df_pacientes):,} pacientes lidos do SQLite")
            
            # Adicionar coordenadas dos municípios
            print("  🌍 Adicionando coordenadas...")
            df_pacientes = df_pacientes.merge(
                self.conn_duckdb.execute("SELECT codigo_ibge, latitude, longitude FROM municipios").df(),
                left_on='cod_municipio',
                right_on='codigo_ibge',
                how='left'
            )
            
            # Preparar dados para inserção
            print("  🔧 Preparando dados...")
            df_pacientes['tipo'] = 'PACIENTE'
            df_pacientes['data_criacao'] = datetime.now()
            df_pacientes['especialidade_necessaria'] = df_pacientes['cid_10'].apply(
                lambda x: self.cid_especialidade_map.get(x[0].upper(), 'Clínica Geral') 
                if x and len(x) > 0 else 'Clínica Geral'
            )
            
            # Inserir no DuckDB
            print("  💾 Inserindo no DuckDB...")
            self.conn_duckdb.execute("""
                INSERT INTO pessoas (
                    id, codigo, tipo, nome_completo, cpf, genero, cod_municipio, bairro,
                    latitude, longitude, convenio, cid_10, especialidade_necessaria, data_criacao
                ) SELECT 
                    id, codigo, tipo, nome_completo, cpf, genero, cod_municipio, bairro,
                    latitude, longitude, convenio, cid_10, especialidade_necessaria, data_criacao
                FROM df_pacientes
            """)
            
            conn_sqlite.close()
            print(f"  ✅ {len(df_pacientes):,} pacientes migrados!")
            
            return True
            
        except Exception as e:
            print(f"❌ Erro na migração: {e}")
            return False
    
    def executar_alocacao_ultra_massiva(self):
        """Executa alocação ultra massiva."""
        try:
            print("\n🚀 Executando ALOCOÇÃO ULTRA MASSIVA...")
            
            # Alocar médicos
            print("  👨‍⚕️ Alocando médicos...")
            self.conn_duckdb.execute('''
                INSERT INTO alocacoes (
                    id, codigo_pessoa, tipo_pessoa, codigo_hospital, especialidade,
                    distancia_km, data_alocacao, prioridade, status
                )
                WITH medicos_hospitais AS (
                    SELECT 
                        p.codigo as codigo_pessoa,
                        h.codigo as codigo_hospital,
                        p.especialidade,
                        6371 * acos(
                            cos(radians(p.latitude)) * cos(radians(h.latitude)) * 
                            cos(radians(h.longitude) - radians(p.longitude)) + 
                            sin(radians(p.latitude)) * sin(radians(h.latitude))
                        ) as distancia_km,
                        CASE WHEN p.cod_municipio = h.cidade THEN 1 ELSE 2 END as prioridade,
                        ROW_NUMBER() OVER (
                            PARTITION BY p.codigo 
                            ORDER BY 
                                CASE WHEN p.cod_municipio = h.cidade THEN 1 ELSE 2 END,
                                6371 * acos(
                                    cos(radians(p.latitude)) * cos(radians(h.latitude)) * 
                                    cos(radians(h.longitude) - radians(p.longitude)) + 
                                    sin(radians(p.latitude)) * sin(radians(h.latitude))
                                )
                        ) as rn
                    FROM pessoas p
                    CROSS JOIN hospitais h
                    WHERE p.tipo = 'MEDICO'
                      AND p.latitude IS NOT NULL AND p.longitude IS NOT NULL
                      AND h.latitude IS NOT NULL AND h.longitude IS NOT NULL
                      AND h.especialidades LIKE '%' || p.especialidade || '%'
                      AND 6371 * acos(
                          cos(radians(p.latitude)) * cos(radians(h.latitude)) * 
                          cos(radians(h.longitude) - radians(p.longitude)) + 
                          sin(radians(p.latitude)) * sin(radians(h.latitude))
                      ) <= 30
                )
                SELECT 
                    ROW_NUMBER() OVER (ORDER BY codigo_pessoa, rn) as id,
                    codigo_pessoa, 'MEDICO' as tipo_pessoa, codigo_hospital, especialidade,
                    distancia_km, CURRENT_TIMESTAMP as data_alocacao, prioridade, 'ATIVA' as status
                FROM medicos_hospitais
                WHERE rn <= 3
            ''')
            
            medicos_count = self.conn_duckdb.execute("SELECT COUNT(*) FROM alocacoes WHERE tipo_pessoa = 'MEDICO'").fetchone()[0]
            print(f"  ✅ {medicos_count:,} alocações de médicos criadas!")
            
            # Alocar pacientes
            print("  🏥 Alocando pacientes...")
            self.conn_duckdb.execute('''
                INSERT INTO alocacoes (
                    id, codigo_pessoa, tipo_pessoa, codigo_hospital, especialidade,
                    distancia_km, data_alocacao, prioridade, status
                )
                WITH pacientes_hospitais AS (
                    SELECT 
                        p.codigo as codigo_pessoa,
                        h.codigo as codigo_hospital,
                        p.especialidade_necessaria as especialidade,
                        6371 * acos(
                            cos(radians(p.latitude)) * cos(radians(h.latitude)) * 
                            cos(radians(h.longitude) - radians(p.longitude)) + 
                            sin(radians(p.latitude)) * sin(radians(h.latitude))
                        ) as distancia_km,
                        ROW_NUMBER() OVER (
                            PARTITION BY p.codigo 
                            ORDER BY 6371 * acos(
                                cos(radians(p.latitude)) * cos(radians(h.latitude)) * 
                                cos(radians(h.longitude) - radians(p.longitude)) + 
                                sin(radians(p.latitude)) * sin(radians(h.latitude))
                            )
                        ) as rn
                    FROM pessoas p
                    CROSS JOIN hospitais h
                    WHERE p.tipo = 'PACIENTE'
                      AND p.latitude IS NOT NULL AND p.longitude IS NOT NULL
                      AND h.latitude IS NOT NULL AND h.longitude IS NOT NULL
                      AND h.especialidades LIKE '%' || p.especialidade_necessaria || '%'
                )
                SELECT 
                    (SELECT COALESCE(MAX(id), 0) FROM alocacoes) + ROW_NUMBER() OVER (ORDER BY codigo_pessoa, rn) as id,
                    codigo_pessoa, 'PACIENTE' as tipo_pessoa, codigo_hospital, especialidade,
                    distancia_km, CURRENT_TIMESTAMP as data_alocacao, 1 as prioridade, 'ATIVA' as status
                FROM pacientes_hospitais
                WHERE rn = 1
            ''')
            
            pacientes_count = self.conn_duckdb.execute("SELECT COUNT(*) FROM alocacoes WHERE tipo_pessoa = 'PACIENTE'").fetchone()[0]
            print(f"  ✅ {pacientes_count:,} alocações de pacientes criadas!")
            
            return True
            
        except Exception as e:
            print(f"❌ Erro na alocação: {e}")
            return False
    
    def executar_sistema_completo(self):
        """Executa o sistema completo ultra rápido."""
        print("🚀 INICIANDO SISTEMA ULTRA RÁPIDO FINAL")
        print("=" * 80)
        
        inicio_total = time.time()
        
        try:
            # 1. Executar processar_ultra_rapido.py
            if not self.executar_processar_ultra_rapido():
                return False
            
            # 2. Conectar DuckDB
            self.conectar_duckdb_ultra()
            
            # 3. Processar estados e municípios
            if not self.processar_estados_municipios():
                return False
            
            # 4. Processar hospitais
            if not self.processar_hospitais_ultra_rapido():
                return False
            
            # 5. Processar médicos
            if not self.processar_medicos_ultra_rapido():
                return False
            
            # 6. Migrar pacientes do SQLite para DuckDB
            if not self.migrar_pacientes_sqlite_para_duckdb():
                return False
            
            # 7. Executar alocação
            if not self.executar_alocacao_ultra_massiva():
                return False
            
            fim_total = time.time()
            tempo_total = fim_total - inicio_total
            
            # Estatísticas finais
            total_pessoas = self.conn_duckdb.execute("SELECT COUNT(*) FROM pessoas").fetchone()[0]
            medicos_count = self.conn_duckdb.execute("SELECT COUNT(*) FROM pessoas WHERE tipo = 'MEDICO'").fetchone()[0]
            pacientes_count = self.conn_duckdb.execute("SELECT COUNT(*) FROM pessoas WHERE tipo = 'PACIENTE'").fetchone()[0]
            hospitais_count = self.conn_duckdb.execute("SELECT COUNT(*) FROM hospitais").fetchone()[0]
            alocacoes_count = self.conn_duckdb.execute("SELECT COUNT(*) FROM alocacoes").fetchone()[0]
            
            print(f"\n🎉 SISTEMA ULTRA RÁPIDO FINAL CONCLUÍDO!")
            print(f"⏱️ Tempo total: {tempo_total:.1f} segundos")
            print(f"📊 Estatísticas:")
            print(f"  👥 Total de pessoas: {total_pessoas:,}")
            print(f"  👨‍⚕️ Médicos: {medicos_count:,}")
            print(f"  🏥 Pacientes: {pacientes_count:,}")
            print(f"  🏥 Hospitais: {hospitais_count:,}")
            print(f"  🔗 Alocações: {alocacoes_count:,}")
            print(f"📁 Banco final salvo em: {self.banco_duckdb}")
            
            # Limpar arquivo temporário
            if os.path.exists(self.banco_sqlite):
                os.remove(self.banco_sqlite)
                print("🧹 Arquivo temporário SQLite removido!")
            
            return True
            
        except Exception as e:
            print(f"❌ Erro no sistema: {e}")
            return False
        finally:
            if self.conn_duckdb:
                self.conn_duckdb.close()

if __name__ == "__main__":
    sistema = SistemaUltraRapidoFinal()
    sistema.executar_sistema_completo()
