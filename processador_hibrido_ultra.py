#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PROCESSADOR HÍBRIDO ULTRA - Usa processar_ultra_rapido.py + DuckDB
Sistema ultra eficiente: SQLite primeiro, depois migra para DuckDB
"""

import xml.etree.ElementTree as ET
import duckdb
import pandas as pd
import sqlite3
import os
import sys
from datetime import datetime
import gc
import time

class ProcessadorHibridoUltra:
    """Processador híbrido que usa SQLite primeiro, depois migra para DuckDB."""
    
    def __init__(self, pasta_data='data', pasta_bancos='bancos_duckdb'):
        self.pasta_data = pasta_data
        self.pasta_bancos = pasta_bancos
        self.banco_sqlite = 'temp_pacientes.db'  # Banco temporário SQLite
        self.banco_duckdb = os.path.join(pasta_bancos, 'sistema_principal.db')
        self.conn_sqlite = None
        self.conn_duckdb = None
        
        # Configurações ultra otimizadas
        self.LOTE_PACIENTES = 5_000_000  # 5 milhões por lote
        self.buffer_pacientes = []
        self.contador_pacientes = 0
        self.contador_erros = 0
        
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
    
    def conectar_sqlite_ultra(self):
        """Conexão SQLite ultra-otimizada (baseada no processar_ultra_rapido.py)."""
        try:
            self.conn_sqlite = sqlite3.connect(self.banco_sqlite, timeout=600)
            
            # OTIMIZAÇÕES EXTREMAS (mesmo do processar_ultra_rapido.py)
            self.conn_sqlite.execute("PRAGMA journal_mode=OFF")
            self.conn_sqlite.execute("PRAGMA synchronous=OFF")
            self.conn_sqlite.execute("PRAGMA cache_size=200000")  # 800MB
            self.conn_sqlite.execute("PRAGMA temp_store=MEMORY")
            self.conn_sqlite.execute("PRAGMA mmap_size=4294967296")  # 4GB
            self.conn_sqlite.execute("PRAGMA page_size=65536")
            self.conn_sqlite.execute("PRAGMA locking_mode=EXCLUSIVE")
            self.conn_sqlite.execute("PRAGMA count_changes=OFF")
            self.conn_sqlite.execute("PRAGMA auto_vacuum=NONE")
            self.conn_sqlite.execute("PRAGMA optimize")
            
            self._criar_tabela_sqlite_ultra()
            print(f"🚀 BANCO SQLITE ULTRA CRIADO: {self.banco_sqlite}")
        except Exception as e:
            print(f"❌ ERRO SQLITE: {e}")
            raise
    
    def _criar_tabela_sqlite_ultra(self):
        """Tabela SQLite ultra-otimizada (mesma do processar_ultra_rapido.py)."""
        sql = '''
        CREATE TABLE IF NOT EXISTS pacientes_ultra (
            id INTEGER PRIMARY KEY,
            codigo TEXT UNIQUE,
            cpf TEXT,
            nome_completo TEXT,
            genero TEXT,
            cod_municipio TEXT,
            bairro TEXT,
            convenio TEXT,
            cid_10 TEXT
        )
        '''
        
        self.conn_sqlite.execute(sql)
        self.conn_sqlite.commit()
        print("✅ TABELA SQLITE ULTRA CRIADA")
    
    def conectar_duckdb_ultra(self):
        """Conexão DuckDB ultra-otimizada."""
        try:
            self.conn_duckdb = duckdb.connect(self.banco_duckdb)
            
            # Configurações de performance máxima
            self.conn_duckdb.execute("SET memory_limit='16GB'")
            self.conn_duckdb.execute("SET threads=16")
            self.conn_duckdb.execute("SET enable_progress_bar=true")
            
            self._criar_estrutura_duckdb_ultra()
            print(f"🚀 BANCO DUCKDB ULTRA CRIADO: {self.banco_duckdb}")
        except Exception as e:
            print(f"❌ ERRO DUCKDB: {e}")
            raise
    
    def _criar_estrutura_duckdb_ultra(self):
        """Cria estrutura DuckDB ultra otimizada."""
        try:
            print("🔧 Criando estrutura DuckDB ultra otimizada...")
            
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
            
            # Criar índices ultra otimizados
            self.conn_duckdb.execute('CREATE INDEX idx_pessoas_tipo ON pessoas(tipo)')
            self.conn_duckdb.execute('CREATE INDEX idx_pessoas_especialidade ON pessoas(especialidade)')
            self.conn_duckdb.execute('CREATE INDEX idx_pessoas_coords ON pessoas(latitude, longitude)')
            self.conn_duckdb.execute('CREATE INDEX idx_hospitais_especialidades ON hospitais(especialidades)')
            self.conn_duckdb.execute('CREATE INDEX idx_alocacoes_pessoa ON alocacoes(codigo_pessoa)')
            
            print("✅ Estrutura DuckDB ultra otimizada criada!")
            
        except Exception as e:
            print(f"❌ Erro ao criar estrutura DuckDB: {e}")
            raise
    
    def _extrair_dados_ultra(self, elemento_paciente):
        """Extração ultra-rápida (mesma do processar_ultra_rapido.py)."""
        dados = [None] * 8  # Lista fixa para máxima velocidade
        
        for child in elemento_paciente:
            if child.tag == 'Codigo' and child.text:
                dados[0] = child.text.strip()
            elif child.tag == 'CPF' and child.text:
                dados[1] = child.text.strip()
            elif child.tag == 'Nome_Completo' and child.text:
                dados[2] = child.text.strip()
            elif child.tag == 'Genero' and child.text:
                dados[3] = child.text.strip()
            elif child.tag == 'Cod_municipio' and child.text:
                dados[4] = child.text.strip()
            elif child.tag == 'Bairro' and child.text:
                dados[5] = child.text.strip()
            elif child.tag == 'Convenio' and child.text:
                dados[6] = child.text.strip()
            elif child.tag == 'CID-10' and child.text:
                dados[7] = child.text.strip()
        
        return dados
    
    def _inserir_lote_sqlite_ultra(self, lote_pacientes):
        """Inserção SQLite ultra-rápida (mesma do processar_ultra_rapido.py)."""
        try:
            # Inserção em massa com prepared statement
            self.conn_sqlite.executemany('''
                INSERT OR REPLACE INTO pacientes_ultra 
                (codigo, cpf, nome_completo, genero, cod_municipio, bairro, convenio, cid_10)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', lote_pacientes)
            
            self.conn_sqlite.commit()
            
            self.contador_pacientes += len(lote_pacientes)
            print(f"⚡ PROCESSADOS: {self.contador_pacientes:,} pacientes")
            
        except Exception as e:
            print(f"❌ ERRO LOTE SQLITE: {e}")
            self.conn_sqlite.rollback()
            self.contador_erros += len(lote_pacientes)
    
    def processar_pacientes_sqlite_ultra(self):
        """Processamento SQLite ultra-rápido (baseado no processar_ultra_rapido.py)."""
        arquivo_xml = f'{self.pasta_data}/pacientes.xml'
        
        if not os.path.exists(arquivo_xml):
            print(f"❌ ARQUIVO NÃO ENCONTRADO: {arquivo_xml}")
            return False
        
        tamanho_gb = os.path.getsize(arquivo_xml) / (1024*1024*1024)
        print(f"\n🏥 Processando PACIENTES no SQLite (ultra rápido)...")
        print(f"📁 Arquivo: {arquivo_xml}")
        print(f"💾 Tamanho: {tamanho_gb:.2f} GB")
        print(f"⚡ Lote: {self.LOTE_PACIENTES:,} pacientes")
        
        inicio = datetime.now()
        
        try:
            # Parser ultra-otimizado (mesmo do processar_ultra_rapido.py)
            context = ET.iterparse(arquivo_xml, events=('start', 'end'))
            context = iter(context)
            event, root = next(context)
            
            for event, elem in context:
                if event == 'end' and elem.tag == 'Paciente':
                    try:
                        dados = self._extrair_dados_ultra(elem)
                        if dados[0]:  # Só processar se tem código
                            self.buffer_pacientes.append(dados)
                        
                        # Processar lote quando atingir tamanho
                        if len(self.buffer_pacientes) >= self.LOTE_PACIENTES:
                            self._inserir_lote_sqlite_ultra(self.buffer_pacientes)
                            self.buffer_pacientes = []
                            gc.collect()
                    
                    except Exception as e:
                        self.contador_erros += 1
                        if self.contador_erros % 10000 == 0:
                            print(f"⚠️ ERROS: {self.contador_erros}")
                    
                    finally:
                        elem.clear()
                        root.clear()
            
            # Processar buffer restante
            if self.buffer_pacientes:
                self._inserir_lote_sqlite_ultra(self.buffer_pacientes)
            
            fim = datetime.now()
            tempo_total = (fim - inicio).total_seconds()
            
            print(f"✅ {self.contador_pacientes:,} pacientes processados no SQLite em {tempo_total:.1f}s!")
            print(f"⚡ Velocidade: {self.contador_pacientes/tempo_total:.0f} pacientes/seg")
            
            return True
            
        except Exception as e:
            print(f"❌ ERRO CRÍTICO SQLITE: {e}")
            return False
    
    def migrar_sqlite_para_duckdb(self):
        """Migra dados do SQLite para DuckDB de forma ultra rápida."""
        try:
            print("\n🔄 Migrando dados do SQLite para DuckDB...")
            
            # Conectar ao SQLite
            conn_sqlite = sqlite3.connect(self.banco_sqlite)
            
            # Migrar pacientes
            print("  📊 Migrando pacientes...")
            df_pacientes = pd.read_sql_query("SELECT * FROM pacientes_ultra", conn_sqlite)
            
            # Adicionar coordenadas dos municípios
            df_pacientes = df_pacientes.merge(
                self.conn_duckdb.execute("SELECT codigo_ibge, latitude, longitude FROM municipios").df(),
                left_on='cod_municipio',
                right_on='codigo_ibge',
                how='left'
            )
            
            # Preparar dados para inserção
            df_pacientes['tipo'] = 'PACIENTE'
            df_pacientes['data_criacao'] = datetime.now()
            df_pacientes['especialidade_necessaria'] = df_pacientes['cid_10'].apply(
                lambda x: self.cid_especialidade_map.get(x[0].upper(), 'Clínica Geral') 
                if x and len(x) > 0 else 'Clínica Geral'
            )
            
            # Inserir no DuckDB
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
    
    def executar_processamento_hibrido(self):
        """Executa o processamento híbrido ultra eficiente."""
        print("🚀 INICIANDO PROCESSAMENTO HÍBRIDO ULTRA")
        print("=" * 80)
        
        inicio_total = time.time()
        
        try:
            # 1. Processar pacientes no SQLite (ultra rápido)
            print("📋 FASE 1: Processando pacientes no SQLite...")
            self.conectar_sqlite_ultra()
            if not self.processar_pacientes_sqlite_ultra():
                return False
            self.conn_sqlite.close()
            
            # 2. Conectar DuckDB e processar outros dados
            print("\n📋 FASE 2: Processando outros dados no DuckDB...")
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
            print("\n📋 FASE 3: Migrando pacientes para DuckDB...")
            if not self.migrar_sqlite_para_duckdb():
                return False
            
            # 7. Executar alocação
            print("\n📋 FASE 4: Executando alocação...")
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
            
            print(f"\n🎉 PROCESSAMENTO HÍBRIDO ULTRA CONCLUÍDO!")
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
            print(f"❌ Erro no processamento híbrido: {e}")
            return False
        finally:
            if self.conn_duckdb:
                self.conn_duckdb.close()

if __name__ == "__main__":
    processador = ProcessadorHibridoUltra()
    processador.executar_processamento_hibrido()
