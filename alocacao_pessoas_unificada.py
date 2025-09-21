#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Sistema de Alocação para Pessoas Unificadas - Ultra Otimizado
"""

import duckdb
from datetime import datetime

class AlocacaoPessoasUnificada:
    """Sistema ultra otimizado para alocar pessoas (médicos e pacientes) nos hospitais."""
    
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
    
    def executar_alocacao_ultra_rapida(self):
        """Executa alocação ultra rápida usando a tabela pessoas unificada."""
        print("🚀 Iniciando alocação ULTRA RÁPIDA com PESSOAS unificadas...")
        print("=" * 70)
        
        inicio = datetime.now()
        
        if not self.conectar():
            return False
        
        try:
            # Limpar alocações existentes
            print("🧹 Limpando alocações existentes...")
            self.conn.execute('DELETE FROM alocacoes')
            
            # Alocar médicos usando SQL direto
            print("\n👨‍⚕️ Alocando médicos...")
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
                        -- Calcular distância usando Haversine
                        6371 * acos(
                            cos(radians(p.latitude)) * cos(radians(m.latitude)) * 
                            cos(radians(m.longitude) - radians(p.longitude)) + 
                            sin(radians(p.latitude)) * sin(radians(m.latitude))
                        ) as distancia_km,
                        CASE WHEN p.cod_municipio = h.cidade THEN 1 ELSE 2 END as prioridade,
                        ROW_NUMBER() OVER (
                            PARTITION BY p.codigo 
                            ORDER BY 
                                CASE WHEN p.cod_municipio = h.cidade THEN 1 ELSE 2 END,
                                6371 * acos(
                                    cos(radians(p.latitude)) * cos(radians(m.latitude)) * 
                                    cos(radians(m.longitude) - radians(p.longitude)) + 
                                    sin(radians(p.latitude)) * sin(radians(m.latitude))
                                )
                        ) as rn
                    FROM pessoas p
                    CROSS JOIN hospitais h
                    LEFT JOIN municipios m ON h.cidade = m.codigo_ibge
                    WHERE p.tipo = 'MEDICO'
                      AND m.latitude IS NOT NULL AND m.longitude IS NOT NULL
                      AND h.especialidades LIKE '%' || p.especialidade || '%'
                      AND 6371 * acos(
                          cos(radians(p.latitude)) * cos(radians(m.latitude)) * 
                          cos(radians(m.longitude) - radians(p.longitude)) + 
                          sin(radians(p.latitude)) * sin(radians(m.latitude))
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
                WHERE rn <= 3  -- Máximo 3 hospitais por médico
            ''')
            
            medicos_count = self.conn.execute("SELECT COUNT(*) FROM alocacoes WHERE tipo_pessoa = 'MEDICO'").fetchone()[0]
            print(f"✅ {medicos_count:,} alocações de médicos criadas!")
            
            # Alocar pacientes usando SQL direto
            print("\n🏥 Alocando pacientes...")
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
                        -- Calcular distância usando Haversine
                        6371 * acos(
                            cos(radians(p.latitude)) * cos(radians(m.latitude)) * 
                            cos(radians(m.longitude) - radians(p.longitude)) + 
                            sin(radians(p.latitude)) * sin(radians(m.latitude))
                        ) as distancia_km,
                        ROW_NUMBER() OVER (
                            PARTITION BY p.codigo 
                            ORDER BY 6371 * acos(
                                cos(radians(p.latitude)) * cos(radians(m.latitude)) * 
                                cos(radians(m.longitude) - radians(p.longitude)) + 
                                sin(radians(p.latitude)) * sin(radians(m.latitude))
                            )
                        ) as rn
                    FROM pessoas p
                    CROSS JOIN hospitais h
                    LEFT JOIN municipios m ON h.cidade = m.codigo_ibge
                    WHERE p.tipo = 'PACIENTE'
                      AND m.latitude IS NOT NULL AND m.longitude IS NOT NULL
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
                WHERE rn = 1  -- Apenas o hospital mais próximo
            ''')
            
            pacientes_count = self.conn.execute("SELECT COUNT(*) FROM alocacoes WHERE tipo_pessoa = 'PACIENTE'").fetchone()[0]
            print(f"✅ {pacientes_count:,} alocações de pacientes criadas!")
            
            fim = datetime.now()
            tempo_total = (fim - inicio).total_seconds()
            
            # Estatísticas finais
            total_alocacoes = self.conn.execute("SELECT COUNT(*) FROM alocacoes").fetchone()[0]
            
            print(f"\n🎉 Alocação ULTRA RÁPIDA finalizada em {tempo_total:.1f} segundos!")
            print(f"📊 Estatísticas finais:")
            print(f"  👨‍⚕️ Médicos alocados: {medicos_count:,}")
            print(f"  🏥 Pacientes alocados: {pacientes_count:,}")
            print(f"  🔗 Total de alocações: {total_alocacoes:,}")
            print(f"  ⚡ Velocidade: {total_alocacoes / tempo_total:,.0f} alocações/segundo")
            
            return True
            
        except Exception as e:
            print(f"❌ Erro na alocação: {e}")
            return False
        finally:
            self.desconectar()
    
    def gerar_relatorios_otimizados(self):
        """Gera relatórios otimizados da nova estrutura."""
        print("\n📊 Gerando relatórios otimizados...")
        
        if not self.conectar():
            return False
        
        try:
            # Relatório de distribuição por tipo
            print("\n📈 Distribuição por tipo de pessoa:")
            distribuicao = self.conn.execute("""
                SELECT 
                    tipo,
                    COUNT(*) as total,
                    ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM pessoas), 2) as percentual
                FROM pessoas 
                GROUP BY tipo 
                ORDER BY total DESC
            """).fetchall()
            
            for tipo, total, percentual in distribuicao:
                print(f"  {tipo}: {total:,} ({percentual}%)")
            
            # Relatório de especialidades mais comuns
            print("\n🏥 Especialidades mais comuns:")
            especialidades = self.conn.execute("""
                SELECT 
                    especialidade,
                    COUNT(*) as total
                FROM pessoas 
                WHERE especialidade IS NOT NULL
                GROUP BY especialidade 
                ORDER BY total DESC 
                LIMIT 10
            """).fetchall()
            
            for especialidade, total in especialidades:
                print(f"  {especialidade}: {total:,}")
            
            # Relatório de alocações por hospital
            print("\n🏥 Top 10 hospitais com mais alocações:")
            hospitais = self.conn.execute("""
                SELECT 
                    h.nome,
                    COUNT(a.id) as total_alocacoes,
                    COUNT(CASE WHEN a.tipo_pessoa = 'MEDICO' THEN 1 END) as medicos,
                    COUNT(CASE WHEN a.tipo_pessoa = 'PACIENTE' THEN 1 END) as pacientes
                FROM alocacoes a
                JOIN hospitais h ON a.codigo_hospital = h.codigo
                GROUP BY h.codigo, h.nome
                ORDER BY total_alocacoes DESC
                LIMIT 10
            """).fetchall()
            
            for nome, total, medicos, pacientes in hospitais:
                print(f"  {nome}: {total:,} ({medicos:,} médicos, {pacientes:,} pacientes)")
            
            return True
            
        except Exception as e:
            print(f"❌ Erro ao gerar relatórios: {e}")
            return False
        finally:
            self.desconectar()

if __name__ == "__main__":
    sistema = AlocacaoPessoasUnificada()
    sistema.executar_alocacao_ultra_rapida()
    sistema.gerar_relatorios_otimizados()
