#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script para analisar dados para alocação de médicos e pacientes
"""

import duckdb
import pandas as pd

def analisar_dados():
    """Analisa os dados para entender especialidades e localizações."""
    
    try:
        conn = duckdb.connect('pacientes_duckdb.db')
        
        print("🔍 Analisando dados para alocação...")
        print("=" * 60)
        
        # 1. Analisar especialidades dos médicos
        print("\n👨‍⚕️ ESPECIALIDADES DOS MÉDICOS:")
        especialidades = conn.execute("""
            SELECT especialidade, COUNT(*) as total
            FROM medicos 
            GROUP BY especialidade 
            ORDER BY total DESC
        """).fetchall()
        
        for esp, total in especialidades:
            print(f"  {esp}: {total:,} médicos")
        
        # 2. Analisar especialidades dos hospitais
        print("\n🏥 ESPECIALIDADES DOS HOSPITAIS:")
        hospitais_esp = conn.execute("""
            SELECT especialidades, COUNT(*) as total
            FROM hospitais 
            GROUP BY especialidades 
            ORDER BY total DESC
            LIMIT 10
        """).fetchall()
        
        for esp, total in hospitais_esp:
            print(f"  {esp}: {total} hospitais")
        
        # 3. Analisar CID-10 dos pacientes
        print("\n🏥 CID-10 DOS PACIENTES:")
        cid10_pacientes = conn.execute("""
            SELECT cid_10, COUNT(*) as total
            FROM pacientes_duckdb 
            WHERE cid_10 IS NOT NULL AND cid_10 != ''
            GROUP BY cid_10 
            ORDER BY total DESC
            LIMIT 10
        """).fetchall()
        
        for cid, total in cid10_pacientes:
            print(f"  {cid}: {total:,} pacientes")
        
        # 4. Verificar médicos e hospitais na mesma cidade
        print("\n🏙️ MÉDICOS E HOSPITAIS NA MESMA CIDADE:")
        mesma_cidade = conn.execute("""
            SELECT COUNT(DISTINCT m.codigo) as medicos_com_hospitais
            FROM medicos m
            INNER JOIN hospitais h ON m.cidade = h.cidade
        """).fetchone()[0]
        
        total_medicos = conn.execute("SELECT COUNT(*) FROM medicos").fetchone()[0]
        print(f"  Médicos com hospitais na mesma cidade: {mesma_cidade:,} de {total_medicos:,}")
        
        # 5. Verificar distribuição geográfica
        print("\n🌍 DISTRIBUIÇÃO GEOGRÁFICA:")
        
        # Estados com mais médicos
        print("  Estados com mais médicos:")
        estados_medicos = conn.execute("""
            SELECT e.nome, COUNT(m.codigo) as total
            FROM medicos m
            INNER JOIN municipios mun ON m.cidade = mun.codigo_ibge
            INNER JOIN estados e ON mun.codigo_uf = e.codigo_uf
            GROUP BY e.nome
            ORDER BY total DESC
            LIMIT 5
        """).fetchall()
        
        for estado, total in estados_medicos:
            print(f"    {estado}: {total:,} médicos")
        
        # Estados com mais hospitais
        print("  Estados com mais hospitais:")
        estados_hospitais = conn.execute("""
            SELECT e.nome, COUNT(h.codigo) as total
            FROM hospitais h
            INNER JOIN municipios mun ON h.cidade = mun.codigo_ibge
            INNER JOIN estados e ON mun.codigo_uf = e.codigo_uf
            GROUP BY e.nome
            ORDER BY total DESC
            LIMIT 5
        """).fetchall()
        
        for estado, total in estados_hospitais:
            print(f"    {estado}: {total} hospitais")
        
        # 6. Verificar compatibilidade CID-10 com especialidades
        print("\n🔗 COMPATIBILIDADE CID-10 COM ESPECIALIDADES:")
        
        # Mapear CID-10 para especialidades (exemplo básico)
        cid_especialidade_map = {
            'A': 'Infectologia',
            'B': 'Infectologia', 
            'C': 'Oncologia',
            'D': 'Hematologia',
            'E': 'Endocrinologia',
            'F': 'Psiquiatria',
            'G': 'Neurologia',
            'H': 'Oftalmologia',
            'I': 'Cardiologia',
            'J': 'Pneumologia',
            'K': 'Gastroenterologia',
            'L': 'Dermatologia',
            'M': 'Reumatologia',
            'N': 'Urologia',
            'O': 'Ginecologia',
            'P': 'Pediatria',
            'Q': 'Cirurgia Geral',
            'R': 'Clínica Geral',
            'S': 'Ortopedia',
            'T': 'Cirurgia Geral',
            'U': 'Clínica Geral',
            'V': 'Cirurgia Geral',
            'W': 'Cirurgia Geral',
            'X': 'Cirurgia Geral',
            'Y': 'Cirurgia Geral',
            'Z': 'Clínica Geral'
        }
        
        print("  Mapeamento CID-10 -> Especialidade:")
        for cid_prefix, especialidade in list(cid_especialidade_map.items())[:10]:
            print(f"    {cid_prefix}xx -> {especialidade}")
        
        conn.close()
        
    except Exception as e:
        print(f"❌ Erro: {e}")

if __name__ == "__main__":
    analisar_dados()

