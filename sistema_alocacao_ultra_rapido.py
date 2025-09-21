import duckdb
import pandas as pd
import numpy as np
from math import radians, cos, sin, asin, sqrt
import os
from datetime import datetime
import multiprocessing as mp
from concurrent.futures import ProcessPoolExecutor
import gc

class SistemaAlocacaoUltraRapido:
    """Sistema de alocação ULTRA RÁPIDO com processamento massivo."""
    
    def __init__(self, banco_duckdb='bancos_duckdb/sistema_principal.db'):
        self.banco_duckdb = banco_duckdb
        self.conn = None
        self.tamanho_lote_medicos = 100000  # 100k médicos por vez
        self.tamanho_lote_pacientes = 5000000  # 5M pacientes por vez
        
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
    
    def conectar_banco(self):
        """Conecta ao banco DuckDB."""
        try:
            self.conn = duckdb.connect(self.banco_duckdb)
            print("✅ Conectado ao banco DuckDB")
            return True
        except Exception as e:
            print(f"❌ Erro ao conectar: {e}")
            return False
    
    def calcular_distancia(self, lat1, lon1, lat2, lon2):
        """Calcula distância entre duas coordenadas em km."""
        if pd.isna(lat1) or pd.isna(lon1) or pd.isna(lat2) or pd.isna(lon2):
            return float('inf')
        
        # Converter para radianos
        lat1, lon1, lat2, lon2 = map(radians, [lat1, lon1, lat2, lon2])
        
        # Fórmula de Haversine
        dlat = lat2 - lat1
        dlon = lon2 - lon1
        a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
        c = 2 * asin(sqrt(a))
        r = 6371  # Raio da Terra em km
        return c * r
    
    def obter_especialidade_cid(self, cid_10):
        """Obtém especialidade baseada no CID-10."""
        if not cid_10 or len(cid_10) == 0:
            return 'Clínica Geral'
        return self.cid_especialidade_map.get(cid_10[0].upper(), 'Clínica Geral')
    
    def alocar_medicos_ultra_rapido(self):
        """Aloca médicos ULTRA RÁPIDO."""
        print("\n🚀 ALOCANDO MÉDICOS ULTRA RÁPIDO")
        print("=" * 50)
        
        try:
            # Buscar médicos
            medicos = self.conn.execute("""
                SELECT p.*, m.latitude as lat_medico, m.longitude as lon_medico
                FROM pessoas p
                LEFT JOIN municipios m ON CAST(p.cod_municipio AS BIGINT) = m.codigo_ibge
                WHERE p.tipo = 'MEDICO' AND p.especialidade IS NOT NULL
                AND m.latitude IS NOT NULL AND m.longitude IS NOT NULL
                ORDER BY p.id
            """).df()
            
            print(f"📊 Total de médicos: {len(medicos):,}")
            
            # Buscar hospitais
            hospitais = self.conn.execute("""
                SELECT h.*, h.latitude as lat_hospital, h.longitude as lon_hospital
                FROM hospitais h
                WHERE h.latitude IS NOT NULL AND h.longitude IS NOT NULL
                ORDER BY h.id
            """).df()
            
            print(f"🏥 Total de hospitais: {len(hospitais):,}")
            
            # Processar em lotes GIGANTES
            total_alocados = 0
            for i in range(0, len(medicos), self.tamanho_lote_medicos):
                lote_medicos = medicos.iloc[i:i+self.tamanho_lote_medicos]
                alocados_lote = self._processar_lote_medicos_ultra_rapido(lote_medicos, hospitais)
                total_alocados += alocados_lote
                print(f"⚡ Processados {min(i+self.tamanho_lote_medicos, len(medicos)):,}/{len(medicos):,} médicos - {alocados_lote:,} alocados")
                gc.collect()  # Limpar memória
            
            print(f"✅ Total de médicos alocados: {total_alocados:,}")
            return True
            
        except Exception as e:
            print(f"❌ Erro na alocação de médicos: {e}")
            return False
    
    def _processar_lote_medicos_ultra_rapido(self, medicos, hospitais):
        """Processa lote de médicos ULTRA RÁPIDO."""
        alocacoes = []
        
        # Processar todos os médicos (sem filtro de especialidade)
        for _, medico in medicos.iterrows():
            alocacoes_medico = []
            
            # Calcular distâncias para todos os hospitais
            for _, hospital in hospitais.iterrows():
                distancia = self.calcular_distancia(
                    medico['lat_medico'], medico['lon_medico'],
                    hospital['lat_hospital'], hospital['lon_hospital']
                )
                
                if distancia <= 30:  # Dentro do raio de 30km
                    alocacoes_medico.append({
                        'distancia': distancia,
                        'hospital': hospital
                    })
            
            # Ordenar por distância e pegar os 3 mais próximos
            alocacoes_medico.sort(key=lambda x: x['distancia'])
            alocacoes_medico = alocacoes_medico[:3]  # Máximo 3 hospitais
            
            # Adicionar alocações
            for alocacao in alocacoes_medico:
                alocacoes.append({
                    'codigo_pessoa': medico['codigo'],
                    'tipo_pessoa': 'MEDICO',
                    'codigo_hospital': alocacao['hospital']['codigo'],
                    'especialidade': medico['especialidade'],
                    'distancia_km': alocacao['distancia'],
                    'data_alocacao': datetime.now(),
                    'prioridade': 1,
                    'status': 'ATIVA'
                })
        
        # Inserir alocações em lote GIGANTE
        if alocacoes:
            df_alocacoes = pd.DataFrame(alocacoes)
            self.conn.execute("""
                INSERT INTO alocacoes (codigo_pessoa, tipo_pessoa, codigo_hospital, especialidade, distancia_km, data_alocacao, prioridade, status)
                SELECT codigo_pessoa, tipo_pessoa, codigo_hospital, especialidade, distancia_km, data_alocacao, prioridade, status
                FROM df_alocacoes
            """)
            self.conn.commit()
        
        return len(alocacoes)
    
    def alocar_pacientes_ultra_rapido(self):
        """Aloca pacientes ULTRA RÁPIDO."""
        print("\n🚀 ALOCANDO PACIENTES ULTRA RÁPIDO")
        print("=" * 50)
        
        try:
            # Buscar pacientes
            pacientes = self.conn.execute("""
                SELECT p.*, m.latitude as lat_paciente, m.longitude as lon_paciente
                FROM pessoas p
                LEFT JOIN municipios m ON CAST(p.cod_municipio AS BIGINT) = m.codigo_ibge
                WHERE p.tipo = 'PACIENTE' AND p.cid_10 IS NOT NULL
                AND m.latitude IS NOT NULL AND m.longitude IS NOT NULL
                ORDER BY p.id
            """).df()
            
            print(f"📊 Total de pacientes: {len(pacientes):,}")
            
            # Buscar hospitais
            hospitais = self.conn.execute("""
                SELECT h.*, h.latitude as lat_hospital, h.longitude as lon_hospital
                FROM hospitais h
                WHERE h.especialidades IS NOT NULL 
                AND h.latitude IS NOT NULL 
                AND h.longitude IS NOT NULL
                ORDER BY h.id
            """).df()
            
            print(f"🏥 Total de hospitais: {len(hospitais):,}")
            
            # Processar em lotes GIGANTES
            total_alocados = 0
            for i in range(0, len(pacientes), self.tamanho_lote_pacientes):
                lote_pacientes = pacientes.iloc[i:i+self.tamanho_lote_pacientes]
                alocados_lote = self._processar_lote_pacientes_ultra_rapido(lote_pacientes, hospitais)
                total_alocados += alocados_lote
                print(f"⚡ Processados {min(i+self.tamanho_lote_pacientes, len(pacientes)):,}/{len(pacientes):,} pacientes - {alocados_lote:,} alocados")
                gc.collect()  # Limpar memória
            
            print(f"✅ Total de pacientes alocados: {total_alocados:,}")
            return True
            
        except Exception as e:
            print(f"❌ Erro na alocação de pacientes: {e}")
            return False
    
    def _processar_lote_pacientes_ultra_rapido(self, pacientes, hospitais):
        """Processa lote de pacientes ULTRA RÁPIDO."""
        alocacoes = []
        
        # Adicionar especialidade necessária
        pacientes['especialidade_necessaria'] = pacientes['cid_10'].apply(self.obter_especialidade_cid)
        
        # Processar cada paciente
        for _, paciente in pacientes.iterrows():
            especialidade_necessaria = paciente['especialidade_necessaria']
            
            # Buscar hospitais compatíveis
            hospitais_compatíveis = hospitais[
                hospitais['especialidades'].str.contains(especialidade_necessaria, na=False)
            ].copy()
            
            if len(hospitais_compatíveis) == 0:
                continue
            
            # Calcular distâncias e encontrar o mais próximo
            melhor_hospital = None
            menor_distancia = float('inf')
            
            for _, hospital in hospitais_compatíveis.iterrows():
                distancia = self.calcular_distancia(
                    paciente['lat_paciente'], paciente['lon_paciente'],
                    hospital['lat_hospital'], hospital['lon_hospital']
                )
                
                if distancia < menor_distancia:
                    menor_distancia = distancia
                    melhor_hospital = hospital
            
            if melhor_hospital is not None:
                alocacoes.append({
                    'codigo_pessoa': paciente['codigo'],
                    'tipo_pessoa': 'PACIENTE',
                    'codigo_hospital': melhor_hospital['codigo'],
                    'especialidade': especialidade_necessaria,
                    'distancia_km': menor_distancia,
                    'data_alocacao': datetime.now(),
                    'prioridade': 1,
                    'status': 'ATIVA'
                })
        
        # Inserir alocações em lote GIGANTE
        if alocacoes:
            df_alocacoes = pd.DataFrame(alocacoes)
            self.conn.execute("""
                INSERT INTO alocacoes (codigo_pessoa, tipo_pessoa, codigo_hospital, especialidade, distancia_km, data_alocacao, prioridade, status)
                SELECT codigo_pessoa, tipo_pessoa, codigo_hospital, especialidade, distancia_km, data_alocacao, prioridade, status
                FROM df_alocacoes
            """)
            self.conn.commit()
        
        return len(alocacoes)
    
    def executar_alocacao_ultra_rapida(self):
        """Executa alocação ULTRA RÁPIDA."""
        print("🚀 SISTEMA DE ALOCAÇÃO ULTRA RÁPIDO")
        print("=" * 60)
        print(f"⏰ Início: {datetime.now().strftime('%H:%M:%S')}")
        print("=" * 60)
        
        inicio_total = datetime.now()
        
        if not self.conectar_banco():
            return False
        
        try:
            # 1. Alocar médicos ULTRA RÁPIDO
            if not self.alocar_medicos_ultra_rapido():
                print("❌ Falha na alocação de médicos")
                return False
            
            # 2. Alocar pacientes ULTRA RÁPIDO
            if not self.alocar_pacientes_ultra_rapido():
                print("❌ Falha na alocação de pacientes")
                return False
            
            # 3. Estatísticas finais
            self._mostrar_estatisticas()
            
            fim_total = datetime.now()
            tempo_total = (fim_total - inicio_total).total_seconds()
            
            print("=" * 60)
            print("🎉 ALOCAÇÃO ULTRA RÁPIDA CONCLUÍDA!")
            print(f"⏱️ Tempo total: {tempo_total:.1f} segundos ({tempo_total/60:.1f} minutos)")
            print("=" * 60)
            
            return True
            
        except Exception as e:
            print(f"❌ Erro geral: {e}")
            return False
        finally:
            if self.conn:
                self.conn.close()
    
    def _mostrar_estatisticas(self):
        """Mostra estatísticas das alocações."""
        print("\n📊 ESTATÍSTICAS DAS ALOCAÇÕES")
        print("=" * 40)
        
        # Total de alocações
        total_alocacoes = self.conn.execute("SELECT COUNT(*) FROM alocacoes").fetchone()[0]
        print(f"📈 Total de alocações: {total_alocacoes:,}")
        
        # Alocações por tipo
        por_tipo = self.conn.execute("""
            SELECT tipo_pessoa, COUNT(*) as total
            FROM alocacoes
            GROUP BY tipo_pessoa
        """).df()
        
        for _, row in por_tipo.iterrows():
            print(f"   {row['tipo_pessoa']}: {row['total']:,}")

if __name__ == "__main__":
    sistema = SistemaAlocacaoUltraRapido()
    sistema.executar_alocacao_ultra_rapida()
