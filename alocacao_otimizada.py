#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Sistema de Alocação Otimizado - Processa em lotes
"""

import duckdb
import math
import random
from datetime import datetime

class AlocacaoOtimizada:
    """Sistema otimizado para alocar médicos e pacientes nos hospitais."""
    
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
    
    def calcular_distancia(self, lat1, lon1, lat2, lon2):
        """Calcula distância entre duas coordenadas usando fórmula de Haversine."""
        if lat1 is None or lon1 is None or lat2 is None or lon2 is None:
            return float('inf')
        
        # Raio da Terra em km
        R = 6371.0
        
        # Converter para radianos
        lat1_rad = math.radians(float(lat1))
        lon1_rad = math.radians(float(lon1))
        lat2_rad = math.radians(float(lat2))
        lon2_rad = math.radians(float(lon2))
        
        # Diferenças
        dlat = lat2_rad - lat1_rad
        dlon = lon2_rad - lon1_rad
        
        # Fórmula de Haversine
        a = math.sin(dlat/2)**2 + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(dlon/2)**2
        c = 2 * math.asin(math.sqrt(a))
        
        return R * c
    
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
            
            # Tabela de capacidade dos hospitais
            self.conn.execute('DROP TABLE IF EXISTS capacidade_hospitais')
            self.conn.execute('''
                CREATE TABLE capacidade_hospitais (
                    codigo_hospital VARCHAR PRIMARY KEY,
                    leitos_totais INTEGER,
                    leitos_ocupados INTEGER,
                    medicos_alocados INTEGER,
                    especialidades VARCHAR
                )
            ''')
            
            print("✅ Tabelas de alocação criadas!")
            return True
            
        except Exception as e:
            print(f"❌ Erro ao criar tabelas: {e}")
            return False
    
    def alocar_medicos_lote(self, limite=1000):
        """Aloca médicos em lotes para otimizar performance."""
        print(f"\n👨‍⚕️ Alocando médicos (lote de {limite:,})...")
        
        try:
            # Obter total de médicos
            total_medicos = self.conn.execute("SELECT COUNT(*) FROM medicos").fetchone()[0]
            print(f"📊 Total de médicos: {total_medicos:,}")
            
            # Obter hospitais uma vez
            hospitais = self.conn.execute("""
                SELECT h.codigo, h.nome, h.cidade, h.especialidades, h.leitos_totais,
                       m.latitude, m.longitude
                FROM hospitais h
                LEFT JOIN municipios m ON h.cidade = m.codigo_ibge
            """).fetchall()
            
            print(f"🏥 Total de hospitais: {len(hospitais):,}")
            
            # Inicializar capacidade dos hospitais
            for hospital in hospitais:
                codigo_hospital, nome, cidade, especialidades, leitos, lat, lon = hospital
                self.conn.execute("""
                    INSERT OR REPLACE INTO capacidade_hospitais 
                    (codigo_hospital, leitos_totais, leitos_ocupados, medicos_alocados, especialidades)
                    VALUES (?, ?, 0, 0, ?)
                """, [codigo_hospital, leitos, especialidades])
            
            # Processar médicos em lotes
            offset = 0
            medico_id = 1
            total_alocacoes = 0
            
            while offset < total_medicos:
                print(f"  Processando lote {offset//limite + 1}...")
                
                # Obter lote de médicos
                medicos_lote = self.conn.execute("""
                    SELECT m.codigo, m.nome_completo, m.especialidade, m.cidade,
                           mun.latitude, mun.longitude
                    FROM medicos m
                    LEFT JOIN municipios mun ON m.cidade = mun.codigo_ibge
                    ORDER BY m.especialidade, m.cidade
                    LIMIT ? OFFSET ?
                """, [limite, offset]).fetchall()
                
                alocacoes_lote = []
                
                for medico in medicos_lote:
                    codigo_medico, nome, especialidade, cidade_medico, lat_medico, lon_medico = medico
                    
                    if not lat_medico or not lon_medico:
                        continue
                    
                    # Buscar hospitais compatíveis
                    hospitais_compatíveis = []
                    
                    for hospital in hospitais:
                        codigo_hospital, nome_hospital, cidade_hospital, especialidades_hospital, leitos, lat_hospital, lon_hospital = hospital
                        
                        # Verificar especialidade
                        if especialidade not in especialidades_hospital:
                            continue
                        
                        if not lat_hospital or not lon_hospital:
                            continue
                        
                        # Calcular distância
                        distancia = self.calcular_distancia(lat_medico, lon_medico, lat_hospital, lon_hospital)
                        
                        # Verificar raio de 30km
                        if distancia <= 30:
                            prioridade = 1 if cidade_medico == cidade_hospital else 2
                            hospitais_compatíveis.append({
                                'codigo_hospital': codigo_hospital,
                                'distancia': distancia,
                                'prioridade': prioridade
                            })
                    
                    # Ordenar e selecionar até 3 hospitais
                    hospitais_compatíveis.sort(key=lambda x: (x['prioridade'], x['distancia']))
                    
                    for hospital_info in hospitais_compatíveis[:3]:
                        alocacoes_lote.append({
                            'id': medico_id,
                            'codigo_medico': codigo_medico,
                            'codigo_hospital': hospital_info['codigo_hospital'],
                            'especialidade': especialidade,
                            'distancia_km': hospital_info['distancia'],
                            'data_alocacao': datetime.now(),
                            'prioridade': hospital_info['prioridade']
                        })
                        medico_id += 1
                
                # Inserir lote no banco
                if alocacoes_lote:
                    for alocacao in alocacoes_lote:
                        self.conn.execute("""
                            INSERT INTO alocacao_medicos 
                            (id, codigo_medico, codigo_hospital, especialidade, distancia_km, data_alocacao, prioridade)
                            VALUES (?, ?, ?, ?, ?, ?, ?)
                        """, [
                            alocacao['id'],
                            alocacao['codigo_medico'],
                            alocacao['codigo_hospital'],
                            alocacao['especialidade'],
                            alocacao['distancia_km'],
                            alocacao['data_alocacao'],
                            alocacao['prioridade']
                        ])
                
                total_alocacoes += len(alocacoes_lote)
                offset += limite
                
                print(f"    Alocações criadas: {len(alocacoes_lote):,} (Total: {total_alocacoes:,})")
            
            print(f"✅ {total_alocacoes:,} alocações de médicos criadas!")
            return True
            
        except Exception as e:
            print(f"❌ Erro na alocação de médicos: {e}")
            return False
    
    def alocar_pacientes_lote(self, limite=5000):
        """Aloca pacientes em lotes para otimizar performance."""
        print(f"\n🏥 Alocando pacientes (lote de {limite:,})...")
        
        try:
            # Obter total de pacientes com CID-10
            total_pacientes = self.conn.execute("""
                SELECT COUNT(*) FROM pacientes_duckdb 
                WHERE cid_10 IS NOT NULL AND cid_10 != ''
            """).fetchone()[0]
            print(f"👥 Total de pacientes: {total_pacientes:,}")
            
            # Obter hospitais com coordenadas
            hospitais = self.conn.execute("""
                SELECT h.codigo, h.nome, h.cidade, h.especialidades, h.leitos_totais,
                       m.latitude, m.longitude
                FROM hospitais h
                LEFT JOIN municipios m ON h.cidade = m.codigo_ibge
            """).fetchall()
            
            # Processar pacientes em lotes
            offset = 0
            paciente_id = 1
            total_alocacoes = 0
            
            while offset < total_pacientes:
                print(f"  Processando lote {offset//limite + 1}...")
                
                # Obter lote de pacientes
                pacientes_lote = self.conn.execute("""
                    SELECT p.codigo, p.nome_completo, p.cod_municipio, p.cid_10,
                           m.latitude, m.longitude
                    FROM pacientes_duckdb p
                    LEFT JOIN municipios m ON p.cod_municipio = m.codigo_ibge
                    WHERE p.cid_10 IS NOT NULL AND p.cid_10 != ''
                    ORDER BY p.cid_10
                    LIMIT ? OFFSET ?
                """, [limite, offset]).fetchall()
                
                alocacoes_lote = []
                
                for paciente in pacientes_lote:
                    codigo_paciente, nome, cidade_paciente, cid_10, lat_paciente, lon_paciente = paciente
                    
                    if not lat_paciente or not lon_paciente:
                        continue
                    
                    # Mapear CID-10 para especialidade
                    especialidade_necessaria = self.cid_especialidade_map.get(cid_10[0].upper(), 'Clínica Geral')
                    
                    # Buscar hospital mais próximo com especialidade compatível
                    melhor_hospital = None
                    menor_distancia = float('inf')
                    
                    for hospital in hospitais:
                        codigo_hospital, nome_hospital, cidade_hospital, especialidades_hospital, leitos, lat_hospital, lon_hospital = hospital
                        
                        # Verificar especialidade
                        if especialidade_necessaria not in especialidades_hospital:
                            continue
                        
                        if not lat_hospital or not lon_hospital:
                            continue
                        
                        # Calcular distância
                        distancia = self.calcular_distancia(lat_paciente, lon_paciente, lat_hospital, lon_hospital)
                        
                        if distancia < menor_distancia:
                            menor_distancia = distancia
                            melhor_hospital = {
                                'codigo_hospital': codigo_hospital,
                                'distancia': distancia
                            }
                    
                    # Alocar no melhor hospital
                    if melhor_hospital:
                        alocacoes_lote.append({
                            'id': paciente_id,
                            'codigo_paciente': codigo_paciente,
                            'codigo_hospital': melhor_hospital['codigo_hospital'],
                            'cid_10': cid_10,
                            'especialidade_necessaria': especialidade_necessaria,
                            'distancia_km': melhor_hospital['distancia'],
                            'data_alocacao': datetime.now(),
                            'prioridade': 1
                        })
                        paciente_id += 1
                
                # Inserir lote no banco
                if alocacoes_lote:
                    for alocacao in alocacoes_lote:
                        self.conn.execute("""
                            INSERT INTO alocacao_pacientes 
                            (id, codigo_paciente, codigo_hospital, cid_10, especialidade_necessaria, distancia_km, data_alocacao, prioridade)
                            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                        """, [
                            alocacao['id'],
                            alocacao['codigo_paciente'],
                            alocacao['codigo_hospital'],
                            alocacao['cid_10'],
                            alocacao['especialidade_necessaria'],
                            alocacao['distancia_km'],
                            alocacao['data_alocacao'],
                            alocacao['prioridade']
                        ])
                
                total_alocacoes += len(alocacoes_lote)
                offset += limite
                
                print(f"    Alocações criadas: {len(alocacoes_lote):,} (Total: {total_alocacoes:,})")
            
            print(f"✅ {total_alocacoes:,} alocações de pacientes criadas!")
            return True
            
        except Exception as e:
            print(f"❌ Erro na alocação de pacientes: {e}")
            return False
    
    def executar_alocacao_completa(self):
        """Executa o processo completo de alocação."""
        print("🚀 Iniciando sistema de alocação otimizado...")
        print("=" * 60)
        
        if not self.conectar():
            return False
        
        try:
            # Criar tabelas
            if not self.criar_tabelas_alocacao():
                return False
            
            # Alocar médicos
            if not self.alocar_medicos_lote(1000):
                return False
            
            # Alocar pacientes
            if not self.alocar_pacientes_lote(5000):
                return False
            
            print("\n🎉 Alocação completa finalizada!")
            return True
            
        except Exception as e:
            print(f"❌ Erro no sistema de alocação: {e}")
            return False
        finally:
            self.desconectar()

if __name__ == "__main__":
    sistema = AlocacaoOtimizada()
    sistema.executar_alocacao_completa()
