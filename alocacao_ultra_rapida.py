#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Sistema de Alocação ULTRA RÁPIDO - Processa milhões de registros em minutos
"""

import duckdb
import math
import random
from datetime import datetime

class AlocacaoUltraRapida:
    """Sistema ultra otimizado para alocar médicos e pacientes nos hospitais."""
    
    def __init__(self, banco_duckdb='pacientes_duckdb.db'):
        self.banco_duckdb = banco_duckdb
        self.conn = None
        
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
    
    def criar_tabelas_alocacao(self):
        """Cria tabelas para armazenar as alocações."""
        try:
            print("🔧 Criando tabelas de alocação...")
            
            # Tabela de alocação de médicos
            self.conn.execute('DROP TABLE IF EXISTS alocacao_medicos')
            self.conn.execute('''
                CREATE TABLE alocacao_medicos (
                    id INTEGER PRIMARY KEY,
                    codigo_medico VARCHAR,
                    codigo_hospital VARCHAR,
                    especialidade VARCHAR,
                    distancia_km DOUBLE,
                    data_alocacao TIMESTAMP,
                    prioridade INTEGER
                )
            ''')
            
            # Tabela de alocação de pacientes
            self.conn.execute('DROP TABLE IF EXISTS alocacao_pacientes')
            self.conn.execute('''
                CREATE TABLE alocacao_pacientes (
                    id INTEGER PRIMARY KEY,
                    codigo_paciente VARCHAR,
                    codigo_hospital VARCHAR,
                    cid_10 VARCHAR,
                    especialidade_necessaria VARCHAR,
                    distancia_km DOUBLE,
                    data_alocacao TIMESTAMP,
                    prioridade INTEGER
                )
            ''')
            
            print("✅ Tabelas de alocação criadas!")
            return True
            
        except Exception as e:
            print(f"❌ Erro ao criar tabelas: {e}")
            return False
    
    def alocar_medicos_sql_direto(self):
        """Aloca médicos usando SQL direto - MUITO MAIS RÁPIDO."""
        print("\n👨‍⚕️ Alocando médicos com SQL direto...")
        
        try:
            # Criar tabela temporária com coordenadas dos médicos
            print("  📊 Preparando dados dos médicos...")
            self.conn.execute('''
                CREATE OR REPLACE TEMPORARY TABLE medicos_com_coords AS
                SELECT m.codigo, m.nome_completo, m.especialidade, m.cidade,
                       mun.latitude, mun.longitude
                FROM medicos m
                LEFT JOIN municipios mun ON m.cidade = mun.codigo_ibge
                WHERE mun.latitude IS NOT NULL AND mun.longitude IS NOT NULL
            ''')
            
            # Criar tabela temporária com coordenadas dos hospitais
            print("  🏥 Preparando dados dos hospitais...")
            self.conn.execute('''
                CREATE OR REPLACE TEMPORARY TABLE hospitais_com_coords AS
                SELECT h.codigo, h.nome, h.cidade, h.especialidades, h.leitos_totais,
                       mun.latitude, mun.longitude
                FROM hospitais h
                LEFT JOIN municipios mun ON h.cidade = mun.codigo_ibge
                WHERE mun.latitude IS NOT NULL AND mun.longitude IS NOT NULL
            ''')
            
            # Alocar médicos usando SQL com função de distância
            print("  🔄 Alocando médicos...")
            self.conn.execute('''
                INSERT INTO alocacao_medicos
                WITH medicos_hospitais AS (
                    SELECT 
                        m.codigo as codigo_medico,
                        h.codigo as codigo_hospital,
                        m.especialidade,
                        -- Calcular distância usando Haversine
                        6371 * acos(
                            cos(radians(m.latitude)) * cos(radians(h.latitude)) * 
                            cos(radians(h.longitude) - radians(m.longitude)) + 
                            sin(radians(m.latitude)) * sin(radians(h.latitude))
                        ) as distancia_km,
                        CASE WHEN m.cidade = h.cidade THEN 1 ELSE 2 END as prioridade,
                        ROW_NUMBER() OVER (
                            PARTITION BY m.codigo 
                            ORDER BY 
                                CASE WHEN m.cidade = h.cidade THEN 1 ELSE 2 END,
                                6371 * acos(
                                    cos(radians(m.latitude)) * cos(radians(h.latitude)) * 
                                    cos(radians(h.longitude) - radians(m.longitude)) + 
                                    sin(radians(m.latitude)) * sin(radians(h.latitude))
                                )
                        ) as rn
                    FROM medicos_com_coords m
                    CROSS JOIN hospitais_com_coords h
                    WHERE 
                        -- Verificar se hospital tem a especialidade do médico
                        h.especialidades LIKE '%' || m.especialidade || '%'
                        -- Verificar distância <= 30km
                        AND 6371 * acos(
                            cos(radians(m.latitude)) * cos(radians(h.latitude)) * 
                            cos(radians(h.longitude) - radians(m.longitude)) + 
                            sin(radians(m.latitude)) * sin(radians(h.latitude))
                        ) <= 30
                )
                SELECT 
                    ROW_NUMBER() OVER (ORDER BY codigo_medico, rn) as id,
                    codigo_medico,
                    codigo_hospital,
                    especialidade,
                    distancia_km,
                    CURRENT_TIMESTAMP as data_alocacao,
                    prioridade
                FROM medicos_hospitais
                WHERE rn <= 3  -- Máximo 3 hospitais por médico
            ''')
            
            # Verificar resultado
            count = self.conn.execute("SELECT COUNT(*) FROM alocacao_medicos").fetchone()[0]
            print(f"✅ {count:,} alocações de médicos criadas!")
            return True
            
        except Exception as e:
            print(f"❌ Erro na alocação de médicos: {e}")
            return False
    
    def alocar_pacientes_sql_direto(self):
        """Aloca pacientes usando SQL direto - MUITO MAIS RÁPIDO."""
        print("\n🏥 Alocando pacientes com SQL direto...")
        
        try:
            # Criar tabela temporária com pacientes e suas especialidades necessárias
            print("  👥 Preparando dados dos pacientes...")
            self.conn.execute('''
                CREATE OR REPLACE TEMPORARY TABLE pacientes_com_especialidade AS
                SELECT p.codigo, p.nome_completo, p.cod_municipio, p.cid_10,
                       mun.latitude, mun.longitude,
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
                       END as especialidade_necessaria
                FROM pacientes_duckdb p
                LEFT JOIN municipios mun ON p.cod_municipio = mun.codigo_ibge
                WHERE p.cid_10 IS NOT NULL AND p.cid_10 != ''
                  AND mun.latitude IS NOT NULL AND mun.longitude IS NOT NULL
            ''')
            
            # Alocar pacientes usando SQL com função de distância
            print("  🔄 Alocando pacientes...")
            self.conn.execute('''
                INSERT INTO alocacao_pacientes
                WITH pacientes_hospitais AS (
                    SELECT 
                        p.codigo as codigo_paciente,
                        h.codigo as codigo_hospital,
                        p.cid_10,
                        p.especialidade_necessaria,
                        -- Calcular distância usando Haversine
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
                    FROM pacientes_com_especialidade p
                    CROSS JOIN hospitais_com_coords h
                    WHERE 
                        -- Verificar se hospital tem a especialidade necessária
                        h.especialidades LIKE '%' || p.especialidade_necessaria || '%'
                )
                SELECT 
                    ROW_NUMBER() OVER (ORDER BY codigo_paciente, rn) as id,
                    codigo_paciente,
                    codigo_hospital,
                    cid_10,
                    especialidade_necessaria,
                    distancia_km,
                    CURRENT_TIMESTAMP as data_alocacao,
                    1 as prioridade
                FROM pacientes_hospitais
                WHERE rn = 1  -- Apenas o hospital mais próximo
            ''')
            
            # Verificar resultado
            count = self.conn.execute("SELECT COUNT(*) FROM alocacao_pacientes").fetchone()[0]
            print(f"✅ {count:,} alocações de pacientes criadas!")
            return True
            
        except Exception as e:
            print(f"❌ Erro na alocação de pacientes: {e}")
            return False
    
    def executar_alocacao_ultra_rapida(self):
        """Executa o processo completo de alocação ultra rápido."""
        print("🚀 Iniciando sistema de alocação ULTRA RÁPIDO...")
        print("=" * 60)
        
        inicio = datetime.now()
        
        if not self.conectar():
            return False
        
        try:
            # Criar tabelas
            if not self.criar_tabelas_alocacao():
                return False
            
            # Alocar médicos
            if not self.alocar_medicos_sql_direto():
                return False
            
            # Alocar pacientes
            if not self.alocar_pacientes_sql_direto():
                return False
            
            fim = datetime.now()
            tempo_total = (fim - inicio).total_seconds()
            
            print(f"\n🎉 Alocação ULTRA RÁPIDA finalizada em {tempo_total:.1f} segundos!")
            
            # Estatísticas finais
            medicos_count = self.conn.execute("SELECT COUNT(*) FROM alocacao_medicos").fetchone()[0]
            pacientes_count = self.conn.execute("SELECT COUNT(*) FROM alocacao_pacientes").fetchone()[0]
            
            print(f"📊 Total de alocações:")
            print(f"  👨‍⚕️ Médicos: {medicos_count:,}")
            print(f"  🏥 Pacientes: {pacientes_count:,}")
            print(f"  ⚡ Velocidade: {(medicos_count + pacientes_count) / tempo_total:,.0f} alocações/segundo")
            
            return True
            
        except Exception as e:
            print(f"❌ Erro no sistema de alocação: {e}")
            return False
        finally:
            self.desconectar()

if __name__ == "__main__":
    sistema = AlocacaoUltraRapida()
    sistema.executar_alocacao_ultra_rapida()

