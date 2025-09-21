#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PROCESSADOR ULTRA MASSIVO - Sistema de processamento em lotes gigantes
Processa milhões de registros em segundos com máxima otimização
"""

import duckdb
import pandas as pd
import os
import time
from datetime import datetime
import gc

class ProcessadorUltraMassivo:
    """Sistema ultra otimizado para processar milhões de registros em lotes massivos."""
    
    def __init__(self, pasta_data='data', pasta_bancos='bancos_duckdb'):
        self.pasta_data = pasta_data
        self.pasta_bancos = pasta_bancos
        self.banco_principal = os.path.join(pasta_bancos, 'sistema_principal.db')
        self.conn = None
        
        # Configurações de lotes ULTRA MASSIVOS
        self.LOTE_PACIENTES = 5_000_000  # 5 milhões por lote
        self.LOTE_MEDICOS = 100_000      # 100 mil por lote
        self.LOTE_HOSPITAIS = 20_000     # 20 mil por lote
        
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
    
    def conectar(self):
        """Conecta ao DuckDB com configurações ultra otimizadas."""
        try:
            # Configurações ultra otimizadas do DuckDB
            self.conn = duckdb.connect(self.banco_principal)
            
            # Configurações de performance MÁXIMA
            self.conn.execute("SET memory_limit='16GB'")
            self.conn.execute("SET threads=16")
            self.conn.execute("SET enable_progress_bar=true")
            
            return True
        except Exception as e:
            print(f"❌ Erro ao conectar: {e}")
            return False
    
    def desconectar(self):
        """Desconecta do DuckDB."""
        if self.conn:
            self.conn.close()
    
    def criar_estrutura_otimizada(self):
        """Cria estrutura de tabelas ultra otimizada."""
        try:
            print("🔧 Criando estrutura ultra otimizada...")
            
            # Tabela PESSOAS unificada com índices otimizados
            self.conn.execute('DROP TABLE IF EXISTS pessoas')
            self.conn.execute('''
                CREATE TABLE pessoas (
                    id BIGINT PRIMARY KEY,
                    codigo VARCHAR UNIQUE,
                    tipo VARCHAR NOT NULL,  -- 'MEDICO' ou 'PACIENTE'
                    nome_completo VARCHAR NOT NULL,
                    cpf VARCHAR,
                    genero VARCHAR,
                    cod_municipio VARCHAR,
                    bairro VARCHAR,
                    cidade VARCHAR,
                    latitude DOUBLE,
                    longitude DOUBLE,
                    -- Campos específicos de médicos
                    especialidade VARCHAR,
                    -- Campos específicos de pacientes
                    convenio VARCHAR,
                    cid_10 VARCHAR,
                    especialidade_necessaria VARCHAR,
                    -- Metadados
                    data_criacao TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    data_atualizacao TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Tabela HOSPITAIS otimizada
            self.conn.execute('DROP TABLE IF EXISTS hospitais')
            self.conn.execute('''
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
            
            # Tabela ALOCOES ultra otimizada
            self.conn.execute('DROP TABLE IF EXISTS alocacoes')
            self.conn.execute('''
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
            print("📊 Criando índices ultra otimizados...")
            self.conn.execute('CREATE INDEX idx_pessoas_tipo ON pessoas(tipo)')
            self.conn.execute('CREATE INDEX idx_pessoas_especialidade ON pessoas(especialidade)')
            self.conn.execute('CREATE INDEX idx_pessoas_cid10 ON pessoas(cid_10)')
            self.conn.execute('CREATE INDEX idx_pessoas_coords ON pessoas(latitude, longitude)')
            self.conn.execute('CREATE INDEX idx_pessoas_municipio ON pessoas(cod_municipio)')
            
            self.conn.execute('CREATE INDEX idx_hospitais_especialidades ON hospitais(especialidades)')
            self.conn.execute('CREATE INDEX idx_hospitais_coords ON hospitais(latitude, longitude)')
            
            self.conn.execute('CREATE INDEX idx_alocacoes_pessoa ON alocacoes(codigo_pessoa)')
            self.conn.execute('CREATE INDEX idx_alocacoes_hospital ON alocacoes(codigo_hospital)')
            self.conn.execute('CREATE INDEX idx_alocacoes_tipo ON alocacoes(tipo_pessoa)')
            
            print("✅ Estrutura ultra otimizada criada!")
            return True
            
        except Exception as e:
            print(f"❌ Erro ao criar estrutura: {e}")
            return False
    
    def processar_estados_municipios(self):
        """Processa estados e municípios em lotes otimizados."""
        try:
            print("\n🌍 Processando ESTADOS e MUNICÍPIOS...")
            
            # Estados
            if os.path.exists(f'{self.pasta_data}/estados.csv'):
                print("  📊 Processando estados...")
                df_estados = pd.read_csv(f'{self.pasta_data}/estados.csv')
                self.conn.execute('DROP TABLE IF EXISTS estados')
                self.conn.execute("CREATE TABLE estados AS SELECT * FROM df_estados")
                print(f"  ✅ {len(df_estados):,} estados processados!")
            
            # Municípios
            if os.path.exists(f'{self.pasta_data}/municipios.csv'):
                print("  📊 Processando municípios...")
                df_municipios = pd.read_csv(f'{self.pasta_data}/municipios.csv')
                self.conn.execute('DROP TABLE IF EXISTS municipios')
                self.conn.execute("CREATE TABLE municipios AS SELECT * FROM df_municipios")
                print(f"  ✅ {len(df_municipios):,} municípios processados!")
            
            return True
            
        except Exception as e:
            print(f"❌ Erro ao processar estados/municípios: {e}")
            return False
    
    def processar_hospitais_ultra_rapido(self):
        """Processa hospitais em lotes ultra otimizados."""
        try:
            print("\n🏥 Processando HOSPITAIS em lotes ultra otimizados...")
            
            if not os.path.exists(f'{self.pasta_data}/hospitais.csv'):
                print("❌ Arquivo hospitais.csv não encontrado!")
                return False
            
            # Ler hospitais
            df_hospitais = pd.read_csv(f'{self.pasta_data}/hospitais.csv')
            total_hospitais = len(df_hospitais)
            print(f"📊 Total de hospitais: {total_hospitais:,}")
            
            # Processar em lotes
            offset = 0
            hospital_id = 1
            
            while offset < total_hospitais:
                lote_atual = min(self.LOTE_HOSPITAIS, total_hospitais - offset)
                print(f"  Processando lote {offset//self.LOTE_HOSPITAIS + 1} ({lote_atual:,} hospitais)...")
                
                # Obter lote
                df_lote = df_hospitais.iloc[offset:offset + lote_atual].copy()
                
                # Adicionar coordenadas dos municípios
                df_lote = df_lote.merge(
                    self.conn.execute("SELECT codigo_ibge, latitude, longitude FROM municipios").df(),
                    left_on='cidade',
                    right_on='codigo_ibge',
                    how='left'
                )
                
                # Preparar dados para inserção
                df_lote['id'] = range(hospital_id, hospital_id + len(df_lote))
                df_lote['data_criacao'] = datetime.now()
                
                # Selecionar apenas as colunas necessárias
                colunas_hospitais = ['id', 'codigo', 'nome', 'cidade', 'bairro', 'especialidades', 'leitos_totais', 'latitude', 'longitude', 'data_criacao']
                df_lote = df_lote[colunas_hospitais]
                
                # Inserir lote
                self.conn.execute("INSERT INTO hospitais SELECT * FROM df_lote")
                
                hospital_id += len(df_lote)
                offset += lote_atual
                
                # Limpar memória
                del df_lote
                gc.collect()
            
            print(f"✅ {total_hospitais:,} hospitais processados!")
            return True
            
        except Exception as e:
            print(f"❌ Erro ao processar hospitais: {e}")
            return False
    
    def processar_medicos_ultra_rapido(self):
        """Processa médicos em lotes de 50 mil."""
        try:
            print("\n👨‍⚕️ Processando MÉDICOS em lotes de {:,}...".format(self.LOTE_MEDICOS))
            
            if not os.path.exists(f'{self.pasta_data}/medicos.csv'):
                print("❌ Arquivo medicos.csv não encontrado!")
                return False
            
            # Ler médicos
            df_medicos = pd.read_csv(f'{self.pasta_data}/medicos.csv')
            total_medicos = len(df_medicos)
            print(f"📊 Total de médicos: {total_medicos:,}")
            
            # Processar em lotes
            offset = 0
            medico_id = 1
            
            while offset < total_medicos:
                lote_atual = min(self.LOTE_MEDICOS, total_medicos - offset)
                print(f"  Processando lote {offset//self.LOTE_MEDICOS + 1} ({lote_atual:,} médicos)...")
                
                # Obter lote
                df_lote = df_medicos.iloc[offset:offset + lote_atual].copy()
                
                # Adicionar coordenadas dos municípios
                df_lote = df_lote.merge(
                    self.conn.execute("SELECT codigo_ibge, latitude, longitude FROM municipios").df(),
                    left_on='cidade',
                    right_on='codigo_ibge',
                    how='left'
                )
                
                # Preparar dados para inserção
                df_lote['id'] = range(medico_id, medico_id + len(df_lote))
                df_lote['tipo'] = 'MEDICO'
                df_lote['cod_municipio'] = df_lote['cidade']
                df_lote['data_criacao'] = datetime.now()
                
                # Inserir lote
                self.conn.execute("""
                    INSERT INTO pessoas (
                        id, codigo, tipo, nome_completo, cod_municipio, cidade,
                        latitude, longitude, especialidade, data_criacao
                    ) SELECT 
                        id, codigo, tipo, nome_completo, cod_municipio, cidade,
                        latitude, longitude, especialidade, data_criacao
                    FROM df_lote
                """)
                
                medico_id += len(df_lote)
                offset += lote_atual
                
                # Limpar memória
                del df_lote
                gc.collect()
            
            print(f"✅ {total_medicos:,} médicos processados!")
            return True
            
        except Exception as e:
            print(f"❌ Erro ao processar médicos: {e}")
            return False
    
    def processar_pacientes_ultra_rapido(self):
        """Processa pacientes em lotes de 5 milhões - ULTRA RÁPIDO."""
        try:
            print("\n🏥 Processando PACIENTES em lotes de {:,}...".format(self.LOTE_PACIENTES))
            
            if not os.path.exists(f'{self.pasta_data}/pacientes.xml'):
                print("❌ Arquivo pacientes.xml não encontrado!")
                return False
            
            # Usar iterparse para processar XML de forma ultra eficiente
            import xml.etree.ElementTree as ET
            
            print("  📖 Processando XML de forma ultra eficiente...")
            
            # Processar em lotes massivos
            paciente_id = 1
            lote_numero = 1
            dados_lote = []
            
            # Usar iterparse para processar XML sem carregar tudo na memória
            for event, elem in ET.iterparse(f'{self.pasta_data}/pacientes.xml', events=('start', 'end')):
                if event == 'end' and elem.tag == 'Paciente':
                    # Extrair dados de forma otimizada
                    codigo = elem.find('Codigo')
                    nome = elem.find('Nome_Completo')
                    
                    if codigo is not None and nome is not None and codigo.text and nome.text:
                        # Extrair todos os dados de uma vez
                        cpf = elem.find('CPF')
                        genero = elem.find('Genero')
                        cod_municipio = elem.find('Cod_municipio')
                        bairro = elem.find('Bairro')
                        convenio = elem.find('Convenio')
                        cid_10 = elem.find('CID-10')
                        
                        # Mapear especialidade necessária
                        especialidade_necessaria = 'Clínica Geral'
                        if cid_10 is not None and cid_10.text and len(cid_10.text) > 0:
                            especialidade_necessaria = self.cid_especialidade_map.get(cid_10.text[0].upper(), 'Clínica Geral')
                        
                        dados_lote.append({
                            'id': paciente_id,
                            'codigo': codigo.text,
                            'tipo': 'PACIENTE',
                            'nome_completo': nome.text,
                            'cpf': cpf.text if cpf is not None else None,
                            'genero': genero.text if genero is not None else None,
                            'cod_municipio': cod_municipio.text if cod_municipio is not None else None,
                            'bairro': bairro.text if bairro is not None else None,
                            'convenio': convenio.text if convenio is not None else None,
                            'cid_10': cid_10.text if cid_10 is not None else None,
                            'especialidade_necessaria': especialidade_necessaria,
                            'data_criacao': datetime.now()
                        })
                        paciente_id += 1
                    
                    # Limpar elemento da memória
                    elem.clear()
                    
                    # Processar lote quando atingir o tamanho
                    if len(dados_lote) >= self.LOTE_PACIENTES:
                        print(f"  Processando lote {lote_numero} ({len(dados_lote):,} pacientes)...")
                        
                        # Converter para DataFrame e processar
                        df_lote = pd.DataFrame(dados_lote)
                        
                        # Adicionar coordenadas dos municípios
                        df_lote = df_lote.merge(
                            self.conn.execute("SELECT codigo_ibge, latitude, longitude FROM municipios").df(),
                            left_on='cod_municipio',
                            right_on='codigo_ibge',
                            how='left'
                        )
                        
                        # Inserir lote de uma vez
                        self.conn.execute("""
                            INSERT INTO pessoas (
                                id, codigo, tipo, nome_completo, cpf, genero, cod_municipio, bairro,
                                latitude, longitude, convenio, cid_10, especialidade_necessaria, data_criacao
                            ) SELECT 
                                id, codigo, tipo, nome_completo, cpf, genero, cod_municipio, bairro,
                                latitude, longitude, convenio, cid_10, especialidade_necessaria, data_criacao
                            FROM df_lote
                        """)
                        
                        # Limpar memória
                        del df_lote, dados_lote
                        dados_lote = []
                        lote_numero += 1
                        gc.collect()
            
            # Processar último lote se houver
            if dados_lote:
                print(f"  Processando lote final {lote_numero} ({len(dados_lote):,} pacientes)...")
                df_lote = pd.DataFrame(dados_lote)
                df_lote = df_lote.merge(
                    self.conn.execute("SELECT codigo_ibge, latitude, longitude FROM municipios").df(),
                    left_on='cod_municipio',
                    right_on='codigo_ibge',
                    how='left'
                )
                self.conn.execute("""
                    INSERT INTO pessoas (
                        id, codigo, tipo, nome_completo, cpf, genero, cod_municipio, bairro,
                        latitude, longitude, convenio, cid_10, especialidade_necessaria, data_criacao
                    ) SELECT 
                        id, codigo, tipo, nome_completo, cpf, genero, cod_municipio, bairro,
                        latitude, longitude, convenio, cid_10, especialidade_necessaria, data_criacao
                    FROM df_lote
                """)
            
            total_processados = paciente_id - 1
            print(f"✅ {total_processados:,} pacientes processados!")
            return True
            
        except Exception as e:
            print(f"❌ Erro ao processar pacientes: {e}")
            return False
    
    def executar_alocacao_ultra_massiva(self):
        """Executa alocação ultra massiva usando SQL direto."""
        try:
            print("\n🚀 Executando ALOCOÇÃO ULTRA MASSIVA...")
            
            # Limpar alocações existentes
            self.conn.execute('DELETE FROM alocacoes')
            
            # Alocar médicos
            print("  👨‍⚕️ Alocando médicos...")
            self.conn.execute('''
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
                    codigo_pessoa,
                    'MEDICO' as tipo_pessoa,
                    codigo_hospital,
                    especialidade,
                    distancia_km,
                    CURRENT_TIMESTAMP as data_alocacao,
                    prioridade,
                    'ATIVA' as status
                FROM medicos_hospitais
                WHERE rn <= 3
            ''')
            
            medicos_count = self.conn.execute("SELECT COUNT(*) FROM alocacoes WHERE tipo_pessoa = 'MEDICO'").fetchone()[0]
            print(f"  ✅ {medicos_count:,} alocações de médicos criadas!")
            
            # Alocar pacientes
            print("  🏥 Alocando pacientes...")
            self.conn.execute('''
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
                    codigo_pessoa,
                    'PACIENTE' as tipo_pessoa,
                    codigo_hospital,
                    especialidade,
                    distancia_km,
                    CURRENT_TIMESTAMP as data_alocacao,
                    1 as prioridade,
                    'ATIVA' as status
                FROM pacientes_hospitais
                WHERE rn = 1
            ''')
            
            pacientes_count = self.conn.execute("SELECT COUNT(*) FROM alocacoes WHERE tipo_pessoa = 'PACIENTE'").fetchone()[0]
            print(f"  ✅ {pacientes_count:,} alocações de pacientes criadas!")
            
            return True
            
        except Exception as e:
            print(f"❌ Erro na alocação: {e}")
            return False
    
    def gerar_relatorios_finais(self):
        """Gera relatórios finais do sistema."""
        try:
            print("\n📊 Gerando relatórios finais...")
            
            # Estatísticas gerais
            total_pessoas = self.conn.execute("SELECT COUNT(*) FROM pessoas").fetchone()[0]
            medicos_count = self.conn.execute("SELECT COUNT(*) FROM pessoas WHERE tipo = 'MEDICO'").fetchone()[0]
            pacientes_count = self.conn.execute("SELECT COUNT(*) FROM pessoas WHERE tipo = 'PACIENTE'").fetchone()[0]
            hospitais_count = self.conn.execute("SELECT COUNT(*) FROM hospitais").fetchone()[0]
            alocacoes_count = self.conn.execute("SELECT COUNT(*) FROM alocacoes").fetchone()[0]
            
            print(f"\n🎉 SISTEMA ULTRA MASSIVO FINALIZADO!")
            print(f"📊 Estatísticas finais:")
            print(f"  👥 Total de pessoas: {total_pessoas:,}")
            print(f"  👨‍⚕️ Médicos: {medicos_count:,}")
            print(f"  🏥 Pacientes: {pacientes_count:,}")
            print(f"  🏥 Hospitais: {hospitais_count:,}")
            print(f"  🔗 Alocações: {alocacoes_count:,}")
            
            # Top especialidades
            print(f"\n🏥 Top 10 especialidades:")
            especialidades = self.conn.execute("""
                SELECT especialidade, COUNT(*) as total
                FROM pessoas 
                WHERE tipo = 'MEDICO' AND especialidade IS NOT NULL
                GROUP BY especialidade 
                ORDER BY total DESC 
                LIMIT 10
            """).fetchall()
            
            for especialidade, total in especialidades:
                print(f"  {especialidade}: {total:,}")
            
            return True
            
        except Exception as e:
            print(f"❌ Erro ao gerar relatórios: {e}")
            return False
    
    def executar_processamento_completo(self):
        """Executa o processamento completo ultra massivo."""
        print("🚀 INICIANDO PROCESSAMENTO ULTRA MASSIVO")
        print("=" * 80)
        
        inicio_total = time.time()
        
        if not self.conectar():
            return False
        
        try:
            # 1. Criar estrutura
            if not self.criar_estrutura_otimizada():
                return False
            
            # 2. Processar estados e municípios
            if not self.processar_estados_municipios():
                return False
            
            # 3. Processar hospitais
            if not self.processar_hospitais_ultra_rapido():
                return False
            
            # 4. Processar médicos
            if not self.processar_medicos_ultra_rapido():
                return False
            
            # 5. Processar pacientes
            if not self.processar_pacientes_ultra_rapido():
                return False
            
            # 6. Executar alocação
            if not self.executar_alocacao_ultra_massiva():
                return False
            
            # 7. Gerar relatórios
            if not self.gerar_relatorios_finais():
                return False
            
            fim_total = time.time()
            tempo_total = fim_total - inicio_total
            
            print(f"\n⚡ PROCESSAMENTO ULTRA MASSIVO CONCLUÍDO!")
            print(f"⏱️ Tempo total: {tempo_total:.1f} segundos")
            print(f"📁 Banco salvo em: {self.banco_principal}")
            
            return True
            
        except Exception as e:
            print(f"❌ Erro no processamento: {e}")
            return False
        finally:
            self.desconectar()

if __name__ == "__main__":
    processador = ProcessadorUltraMassivo()
    processador.executar_processamento_completo()
