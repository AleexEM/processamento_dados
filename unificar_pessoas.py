#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Sistema de Unificação de Pessoas - Médicos e Pacientes em uma tabela otimizada
"""

import duckdb
from datetime import datetime

class UnificadorPessoas:
    """Sistema para unificar médicos e pacientes em uma tabela pessoas otimizada."""
    
    def __init__(self, banco_duckdb='pacientes_duckdb.db'):
        self.banco_duckdb = banco_duckdb
        self.conn = None
    
    def conectar(self):
        """Conecta ao DuckDB."""
        try:
            self.conn = duckdb.connect(self.banco_duckdb)
            return True
        except Exception as e:
            print(f"Erro ao conectar: {e}")
            return False
    
    def desconectar(self):
        """Desconecta do DuckDB."""
        if self.conn:
            self.conn.close()
    
    def criar_tabela_pessoas_unificada(self):
        """Cria tabela pessoas unificada com médicos e pacientes."""
        try:
            print("🔧 Criando tabela PESSOAS unificada...")
            
            # Criar tabela pessoas com estrutura otimizada
            self.conn.execute('DROP TABLE IF EXISTS pessoas')
            self.conn.execute('''
                CREATE TABLE pessoas (
                    id INTEGER PRIMARY KEY,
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
            
            # Criar índices para otimizar consultas
            print("📊 Criando índices otimizados...")
            self.conn.execute('CREATE INDEX idx_pessoas_tipo ON pessoas(tipo)')
            self.conn.execute('CREATE INDEX idx_pessoas_especialidade ON pessoas(especialidade)')
            self.conn.execute('CREATE INDEX idx_pessoas_cid10 ON pessoas(cid_10)')
            self.conn.execute('CREATE INDEX idx_pessoas_municipio ON pessoas(cod_municipio)')
            self.conn.execute('CREATE INDEX idx_pessoas_coords ON pessoas(latitude, longitude)')
            
            print("✅ Tabela PESSOAS criada com sucesso!")
            return True
            
        except Exception as e:
            print(f"❌ Erro ao criar tabela pessoas: {e}")
            return False
    
    def migrar_medicos_para_pessoas(self):
        """Migra médicos para a tabela pessoas."""
        try:
            print("\n👨‍⚕️ Migrando médicos para tabela PESSOAS...")
            
            # Obter contagem inicial
            total_medicos = self.conn.execute("SELECT COUNT(*) FROM medicos").fetchone()[0]
            print(f"📊 Total de médicos: {total_medicos:,}")
            
            # Migrar médicos com coordenadas
            self.conn.execute('''
                INSERT INTO pessoas (
                    id, codigo, tipo, nome_completo, cod_municipio, cidade,
                    latitude, longitude, especialidade, data_criacao
                )
                SELECT 
                    ROW_NUMBER() OVER (ORDER BY m.codigo) as id,
                    m.codigo,
                    'MEDICO' as tipo,
                    m.nome_completo,
                    m.cidade as cod_municipio,
                    m.cidade,
                    mun.latitude,
                    mun.longitude,
                    m.especialidade,
                    CURRENT_TIMESTAMP
                FROM medicos m
                LEFT JOIN municipios mun ON m.cidade = mun.codigo_ibge
                WHERE mun.latitude IS NOT NULL AND mun.longitude IS NOT NULL
            ''')
            
            # Verificar resultado
            medicos_migrados = self.conn.execute("SELECT COUNT(*) FROM pessoas WHERE tipo = 'MEDICO'").fetchone()[0]
            print(f"✅ {medicos_migrados:,} médicos migrados!")
            return True
            
        except Exception as e:
            print(f"❌ Erro ao migrar médicos: {e}")
            return False
    
    def migrar_pacientes_para_pessoas(self):
        """Migra pacientes para a tabela pessoas."""
        try:
            print("\n🏥 Migrando pacientes para tabela PESSOAS...")
            
            # Obter contagem inicial
            total_pacientes = self.conn.execute("SELECT COUNT(*) FROM pacientes_duckdb").fetchone()[0]
            print(f"📊 Total de pacientes: {total_pacientes:,}")
            
            # Migrar pacientes com coordenadas e especialidade necessária
            self.conn.execute('''
                INSERT INTO pessoas (
                    id, codigo, tipo, nome_completo, cpf, genero, cod_municipio, bairro,
                    latitude, longitude, convenio, cid_10, especialidade_necessaria, data_criacao
                )
                SELECT 
                    (SELECT COALESCE(MAX(id), 0) FROM pessoas) + ROW_NUMBER() OVER (ORDER BY p.codigo) as id,
                    p.codigo,
                    'PACIENTE' as tipo,
                    p.nome_completo,
                    p.cpf,
                    p.genero,
                    p.cod_municipio,
                    p.bairro,
                    mun.latitude,
                    mun.longitude,
                    p.convenio,
                    p.cid_10,
                    CASE 
                        WHEN p.cid_10 LIKE 'A%' OR p.cid_10 LIKE 'B%' THEN 'Infectologia'
                        WHEN p.cid_10 LIKE 'C%' THEN 'Oncologia'
                        WHEN p.cid_10 LIKE 'D%' THEN 'Hematologia'
                        WHEN p.cid_10 LIKE 'E%' THEN 'Endocrinologia'
                        WHEN p.cid_10 LIKE 'F%' THEN 'Psiquiatria'
                        WHEN p.cid_10 LIKE 'G%' THEN 'Neurologia'
                        WHEN p.cid_10 LIKE 'H%' THEN 'Oftalmologia'
                        WHEN p.cid_10 LIKE 'I%' THEN 'Cardiologia'
                        WHEN p.cid_10 LIKE 'J%' THEN 'Pneumologia'
                        WHEN p.cid_10 LIKE 'K%' THEN 'Gastroenterologia'
                        WHEN p.cid_10 LIKE 'L%' THEN 'Dermatologia'
                        WHEN p.cid_10 LIKE 'M%' THEN 'Reumatologia'
                        WHEN p.cid_10 LIKE 'N%' THEN 'Urologia'
                        WHEN p.cid_10 LIKE 'O%' THEN 'Ginecologia'
                        WHEN p.cid_10 LIKE 'P%' THEN 'Pediatria'
                        WHEN p.cid_10 LIKE 'Q%' OR p.cid_10 LIKE 'S%' OR p.cid_10 LIKE 'T%' OR p.cid_10 LIKE 'V%' OR p.cid_10 LIKE 'W%' OR p.cid_10 LIKE 'X%' OR p.cid_10 LIKE 'Y%' THEN 'Cirurgia Geral'
                        ELSE 'Clínica Geral'
                    END as especialidade_necessaria,
                    CURRENT_TIMESTAMP
                FROM pacientes_duckdb p
                LEFT JOIN municipios mun ON p.cod_municipio = mun.codigo_ibge
                WHERE mun.latitude IS NOT NULL AND mun.longitude IS NOT NULL
            ''')
            
            # Verificar resultado
            pacientes_migrados = self.conn.execute("SELECT COUNT(*) FROM pessoas WHERE tipo = 'PACIENTE'").fetchone()[0]
            print(f"✅ {pacientes_migrados:,} pacientes migrados!")
            return True
            
        except Exception as e:
            print(f"❌ Erro ao migrar pacientes: {e}")
            return False
    
    def criar_tabelas_alocacao_otimizadas(self):
        """Cria tabelas de alocação otimizadas para a nova estrutura."""
        try:
            print("\n🔧 Criando tabelas de alocação otimizadas...")
            
            # Tabela de alocação unificada
            self.conn.execute('DROP TABLE IF EXISTS alocacoes')
            self.conn.execute('''
                CREATE TABLE alocacoes (
                    id INTEGER PRIMARY KEY,
                    codigo_pessoa VARCHAR NOT NULL,
                    tipo_pessoa VARCHAR NOT NULL,  -- 'MEDICO' ou 'PACIENTE'
                    codigo_hospital VARCHAR NOT NULL,
                    especialidade VARCHAR,
                    distancia_km DOUBLE,
                    data_alocacao TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    prioridade INTEGER,
                    status VARCHAR DEFAULT 'ATIVA'  -- 'ATIVA', 'CANCELADA', 'FINALIZADA'
                )
            ''')
            
            # Criar índices para alocações
            self.conn.execute('CREATE INDEX idx_alocacoes_pessoa ON alocacoes(codigo_pessoa)')
            self.conn.execute('CREATE INDEX idx_alocacoes_hospital ON alocacoes(codigo_hospital)')
            self.conn.execute('CREATE INDEX idx_alocacoes_tipo ON alocacoes(tipo_pessoa)')
            self.conn.execute('CREATE INDEX idx_alocacoes_especialidade ON alocacoes(especialidade)')
            
            print("✅ Tabelas de alocação otimizadas criadas!")
            return True
            
        except Exception as e:
            print(f"❌ Erro ao criar tabelas de alocação: {e}")
            return False
    
    def migrar_alocacoes_existentes(self):
        """Migra alocações existentes para a nova estrutura."""
        try:
            print("\n🔄 Migrando alocações existentes...")
            
            # Migrar alocações de médicos
            medicos_alocacoes = self.conn.execute("SELECT COUNT(*) FROM alocacao_medicos").fetchone()[0]
            if medicos_alocacoes > 0:
                print(f"  📊 Migrando {medicos_alocacoes:,} alocações de médicos...")
                self.conn.execute('''
                    INSERT INTO alocacoes (
                        id, codigo_pessoa, tipo_pessoa, codigo_hospital, especialidade,
                        distancia_km, data_alocacao, prioridade, status
                    )
                    SELECT 
                        ROW_NUMBER() OVER (ORDER BY codigo_medico) as id,
                        codigo_medico, 'MEDICO', codigo_hospital, especialidade,
                        distancia_km, data_alocacao, prioridade, 'ATIVA'
                    FROM alocacao_medicos
                ''')
            
            # Migrar alocações de pacientes
            pacientes_alocacoes = self.conn.execute("SELECT COUNT(*) FROM alocacao_pacientes").fetchone()[0]
            if pacientes_alocacoes > 0:
                print(f"  📊 Migrando {pacientes_alocacoes:,} alocações de pacientes...")
                self.conn.execute('''
                    INSERT INTO alocacoes (
                        id, codigo_pessoa, tipo_pessoa, codigo_hospital, especialidade,
                        distancia_km, data_alocacao, prioridade, status
                    )
                    SELECT 
                        (SELECT COALESCE(MAX(id), 0) FROM alocacoes) + ROW_NUMBER() OVER (ORDER BY codigo_paciente) as id,
                        codigo_paciente, 'PACIENTE', codigo_hospital, especialidade_necessaria,
                        distancia_km, data_alocacao, prioridade, 'ATIVA'
                    FROM alocacao_pacientes
                ''')
            
            total_alocacoes = self.conn.execute("SELECT COUNT(*) FROM alocacoes").fetchone()[0]
            print(f"✅ {total_alocacoes:,} alocações migradas!")
            return True
            
        except Exception as e:
            print(f"❌ Erro ao migrar alocações: {e}")
            return False
    
    def executar_unificacao_completa(self):
        """Executa o processo completo de unificação."""
        print("🚀 Iniciando unificação de PESSOAS...")
        print("=" * 60)
        
        inicio = datetime.now()
        
        if not self.conectar():
            return False
        
        try:
            # 1. Criar tabela pessoas unificada
            if not self.criar_tabela_pessoas_unificada():
                return False
            
            # 2. Migrar médicos
            if not self.migrar_medicos_para_pessoas():
                return False
            
            # 3. Migrar pacientes
            if not self.migrar_pacientes_para_pessoas():
                return False
            
            # 4. Criar tabelas de alocação otimizadas
            if not self.criar_tabelas_alocacao_otimizadas():
                return False
            
            # 5. Migrar alocações existentes
            if not self.migrar_alocacoes_existentes():
                return False
            
            fim = datetime.now()
            tempo_total = (fim - inicio).total_seconds()
            
            # Estatísticas finais
            total_pessoas = self.conn.execute("SELECT COUNT(*) FROM pessoas").fetchone()[0]
            medicos_count = self.conn.execute("SELECT COUNT(*) FROM pessoas WHERE tipo = 'MEDICO'").fetchone()[0]
            pacientes_count = self.conn.execute("SELECT COUNT(*) FROM pessoas WHERE tipo = 'PACIENTE'").fetchone()[0]
            alocacoes_count = self.conn.execute("SELECT COUNT(*) FROM alocacoes").fetchone()[0]
            
            print(f"\n🎉 Unificação completa finalizada em {tempo_total:.1f} segundos!")
            print(f"📊 Estatísticas finais:")
            print(f"  👥 Total de pessoas: {total_pessoas:,}")
            print(f"  👨‍⚕️ Médicos: {medicos_count:,}")
            print(f"  🏥 Pacientes: {pacientes_count:,}")
            print(f"  🔗 Alocações: {alocacoes_count:,}")
            
            return True
            
        except Exception as e:
            print(f"❌ Erro na unificação: {e}")
            return False
        finally:
            self.desconectar()

if __name__ == "__main__":
    unificador = UnificadorPessoas()
    unificador.executar_unificacao_completa()
