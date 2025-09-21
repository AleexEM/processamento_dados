#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Sistema de Alocação Inteligente de Médicos e Pacientes
"""

import duckdb
import math
import random
from datetime import datetime

class SistemaAlocacao:
    """Sistema para alocar médicos e pacientes nos hospitais."""
    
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
        # Raio da Terra em km
        R = 6371.0
        
        # Converter para radianos
        lat1_rad = math.radians(lat1)
        lon1_rad = math.radians(lon1)
        lat2_rad = math.radians(lat2)
        lon2_rad = math.radians(lon2)
        
        # Diferenças
        dlat = lat2_rad - lat1_rad
        dlon = lon2_rad - lon1_rad
        
        # Fórmula de Haversine
        a = math.sin(dlat/2)**2 + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(dlon/2)**2
        c = 2 * math.asin(math.sqrt(a))
        
        return R * c
    
    def obter_coordenadas_cidade(self, codigo_cidade):
        """Obtém coordenadas de uma cidade pelo código."""
        try:
            resultado = self.conn.execute("""
                SELECT latitude, longitude 
                FROM municipios 
                WHERE codigo_ibge = ?
            """, [codigo_cidade]).fetchone()
            
            if resultado:
                return resultado[0], resultado[1]
            return None, None
        except:
            return None, None
    
    def mapear_cid_para_especialidade(self, cid_10):
        """Mapeia CID-10 para especialidade médica."""
        if not cid_10 or len(cid_10) < 1:
            return 'Clínica Geral'
        
        primeira_letra = cid_10[0].upper()
        return self.cid_especialidade_map.get(primeira_letra, 'Clínica Geral')
    
    def criar_tabelas_alocacao(self):
        """Cria tabelas para armazenar as alocações."""
        try:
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
            
            print("✅ Tabelas de alocação criadas com sucesso!")
            return True
            
        except Exception as e:
            print(f"❌ Erro ao criar tabelas: {e}")
            return False
    
    def alocar_medicos(self):
        """Aloca médicos nos hospitais respeitando as regras."""
        print("\n👨‍⚕️ Alocando médicos nos hospitais...")
        
        try:
            # Obter todos os médicos
            medicos = self.conn.execute("""
                SELECT codigo, nome_completo, especialidade, cidade
                FROM medicos
                ORDER BY especialidade, cidade
            """).fetchall()
            
            print(f"📊 Total de médicos: {len(medicos):,}")
            
            # Obter todos os hospitais
            hospitais = self.conn.execute("""
                SELECT codigo, nome, cidade, especialidades, leitos_totais
                FROM hospitais
            """).fetchall()
            
            print(f"🏥 Total de hospitais: {len(hospitais):,}")
            
            # Inicializar capacidade dos hospitais
            for hospital in hospitais:
                codigo_hospital, nome, cidade, especialidades, leitos = hospital
                self.conn.execute("""
                    INSERT INTO capacidade_hospitais (codigo_hospital, leitos_totais, leitos_ocupados, medicos_alocados, especialidades)
                    VALUES (?, ?, 0, 0, ?)
                """, [codigo_hospital, leitos, especialidades])
            
            alocacoes_medicos = []
            medico_id = 1
            
            for medico in medicos:
                codigo_medico, nome, especialidade, cidade_medico = medico
                
                # Obter coordenadas do médico
                lat_medico, lon_medico = self.obter_coordenadas_cidade(cidade_medico)
                if not lat_medico or not lon_medico:
                    continue
                
                # Buscar hospitais compatíveis
                hospitais_compatíveis = []
                
                for hospital in hospitais:
                    codigo_hospital, nome_hospital, cidade_hospital, especialidades_hospital, leitos = hospital
                    
                    # Verificar se o hospital tem a especialidade do médico
                    if especialidade not in especialidades_hospital:
                        continue
                    
                    # Obter coordenadas do hospital
                    lat_hospital, lon_hospital = self.obter_coordenadas_cidade(cidade_hospital)
                    if not lat_hospital or not lon_hospital:
                        continue
                    
                    # Calcular distância
                    distancia = self.calcular_distancia(lat_medico, lon_medico, lat_hospital, lon_hospital)
                    
                    # Verificar se está dentro do raio de 30km
                    if distancia <= 30:
                        prioridade = 1 if cidade_medico == cidade_hospital else 2
                        hospitais_compatíveis.append({
                            'codigo_hospital': codigo_hospital,
                            'distancia': distancia,
                            'prioridade': prioridade
                        })
                
                # Ordenar por prioridade (mesma cidade primeiro) e distância
                hospitais_compatíveis.sort(key=lambda x: (x['prioridade'], x['distancia']))
                
                # Alocar em até 3 hospitais
                hospitais_alocados = hospitais_compatíveis[:3]
                
                for hospital_info in hospitais_alocados:
                    alocacoes_medicos.append({
                        'id': medico_id,
                        'codigo_medico': codigo_medico,
                        'codigo_hospital': hospital_info['codigo_hospital'],
                        'especialidade': especialidade,
                        'distancia_km': hospital_info['distancia'],
                        'data_alocacao': datetime.now(),
                        'prioridade': hospital_info['prioridade']
                    })
                    medico_id += 1
                
                if len(alocacoes_medicos) % 10000 == 0:
                    print(f"  Processados {len(alocacoes_medicos):,} alocações...")
            
            # Inserir alocações no banco
            print("📥 Inserindo alocações de médicos...")
            for alocacao in alocacoes_medicos:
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
            
            print(f"✅ {len(alocacoes_medicos):,} alocações de médicos criadas!")
            return True
            
        except Exception as e:
            print(f"❌ Erro na alocação de médicos: {e}")
            return False
    
    def alocar_pacientes(self):
        """Aloca pacientes nos hospitais respeitando as regras."""
        print("\n🏥 Alocando pacientes nos hospitais...")
        
        try:
            # Obter pacientes com CID-10
            pacientes = self.conn.execute("""
                SELECT codigo, nome_completo, cod_municipio, cid_10
                FROM pacientes_duckdb
                WHERE cid_10 IS NOT NULL AND cid_10 != ''
                ORDER BY cid_10
            """).fetchall()
            
            print(f"👥 Total de pacientes: {len(pacientes):,}")
            
            # Obter hospitais com suas especialidades
            hospitais = self.conn.execute("""
                SELECT h.codigo, h.nome, h.cidade, h.especialidades, h.leitos_totais
                FROM hospitais h
            """).fetchall()
            
            alocacoes_pacientes = []
            paciente_id = 1
            
            for paciente in pacientes:
                codigo_paciente, nome, cidade_paciente, cid_10 = paciente
                
                # Mapear CID-10 para especialidade necessária
                especialidade_necessaria = self.mapear_cid_para_especialidade(cid_10)
                
                # Obter coordenadas do paciente
                lat_paciente, lon_paciente = self.obter_coordenadas_cidade(cidade_paciente)
                if not lat_paciente or not lon_paciente:
                    continue
                
                # Buscar hospitais compatíveis
                hospitais_compatíveis = []
                
                for hospital in hospitais:
                    codigo_hospital, nome_hospital, cidade_hospital, especialidades_hospital, leitos = hospital
                    
                    # Verificar se o hospital tem a especialidade necessária
                    if especialidade_necessaria not in especialidades_hospital:
                        continue
                    
                    # Obter coordenadas do hospital
                    lat_hospital, lon_hospital = self.obter_coordenadas_cidade(cidade_hospital)
                    if not lat_hospital or not lon_hospital:
                        continue
                    
                    # Calcular distância
                    distancia = self.calcular_distancia(lat_paciente, lon_paciente, lat_hospital, lon_hospital)
                    
                    hospitais_compatíveis.append({
                        'codigo_hospital': codigo_hospital,
                        'distancia': distancia
                    })
                
                # Ordenar por distância (mais próximo primeiro)
                hospitais_compatíveis.sort(key=lambda x: x['distancia'])
                
                # Alocar no hospital mais próximo
                if hospitais_compatíveis:
                    hospital_escolhido = hospitais_compatíveis[0]
                    
                    alocacoes_pacientes.append({
                        'id': paciente_id,
                        'codigo_paciente': codigo_paciente,
                        'codigo_hospital': hospital_escolhido['codigo_hospital'],
                        'cid_10': cid_10,
                        'especialidade_necessaria': especialidade_necessaria,
                        'distancia_km': hospital_escolhido['distancia'],
                        'data_alocacao': datetime.now(),
                        'prioridade': 1
                    })
                    paciente_id += 1
                
                if len(alocacoes_pacientes) % 50000 == 0:
                    print(f"  Processados {len(alocacoes_pacientes):,} alocações...")
            
            # Inserir alocações no banco
            print("📥 Inserindo alocações de pacientes...")
            for alocacao in alocacoes_pacientes:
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
            
            print(f"✅ {len(alocacoes_pacientes):,} alocações de pacientes criadas!")
            return True
            
        except Exception as e:
            print(f"❌ Erro na alocação de pacientes: {e}")
            return False
    
    def executar_alocacao_completa(self):
        """Executa o processo completo de alocação."""
        print("🚀 Iniciando sistema de alocação...")
        print("=" * 60)
        
        if not self.conectar():
            return False
        
        try:
            # Criar tabelas
            if not self.criar_tabelas_alocacao():
                return False
            
            # Alocar médicos
            if not self.alocar_medicos():
                return False
            
            # Alocar pacientes
            if not self.alocar_pacientes():
                return False
            
            print("\n🎉 Alocação completa finalizada!")
            return True
            
        except Exception as e:
            print(f"❌ Erro no sistema de alocação: {e}")
            return False
        finally:
            self.desconectar()

if __name__ == "__main__":
    sistema = SistemaAlocacao()
    sistema.executar_alocacao_completa()

