#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Teste para verificar se os municípios estão sendo carregados corretamente
"""

import duckdb
import os

def testar_municipios():
    """Testa a integração dos municípios."""
    
    banco_duckdb = 'pacientes_duckdb.db'
    
    if not os.path.exists(banco_duckdb):
        print(f"❌ Banco DuckDB não encontrado: {banco_duckdb}")
        return
    
    try:
        # Conectar ao DuckDB
        conn = duckdb.connect(banco_duckdb)
        print(f"✅ Conectado ao DuckDB: {banco_duckdb}")
        
        # Verificar se a tabela de municípios existe
        resultado = conn.execute("""
            SELECT COUNT(*) 
            FROM information_schema.tables 
            WHERE table_name = 'municipios'
        """).fetchone()
        
        if resultado[0] == 0:
            print("❌ Tabela de municípios não encontrada!")
            return
        
        print("✅ Tabela de municípios encontrada")
        
        # Contar municípios
        resultado = conn.execute("SELECT COUNT(*) FROM municipios").fetchone()
        total_municipios = resultado[0]
        print(f"📊 Total de municípios: {total_municipios:,}")
        
        # Verificar alguns municípios
        print("\n🔍 Primeiros 10 municípios:")
        resultado = conn.execute("""
            SELECT codigo_ibge, nome 
            FROM municipios 
            ORDER BY codigo_ibge 
            LIMIT 10
        """).fetchall()
        
        for codigo, nome in resultado:
            print(f"  {codigo}: {nome}")
        
        # Verificar pacientes com municípios
        print("\n👥 Pacientes com municípios válidos:")
        resultado = conn.execute("""
            SELECT COUNT(*) 
            FROM pacientes_duckdb p 
            INNER JOIN municipios m ON p.cod_municipio = m.codigo_ibge
        """).fetchone()
        pacientes_com_municipio = resultado[0]
        
        resultado = conn.execute("SELECT COUNT(*) FROM pacientes_duckdb").fetchone()
        total_pacientes = resultado[0]
        
        print(f"  Pacientes com município válido: {pacientes_com_municipio:,} de {total_pacientes:,}")
        
        # Testar query de exemplo
        print("\n📋 Exemplo de JOIN:")
        resultado = conn.execute("""
            SELECT p.nome_completo, p.cod_municipio, COALESCE(m.nome, p.cod_municipio) as municipio_nome
            FROM pacientes_duckdb p 
            LEFT JOIN municipios m ON p.cod_municipio = m.codigo_ibge
            WHERE p.cod_municipio IS NOT NULL
            LIMIT 5
        """).fetchall()
        
        for nome, codigo, municipio_nome in resultado:
            print(f"  {nome} - {codigo} -> {municipio_nome}")
        
        # Verificar top municípios
        print("\n🏆 Top 10 municípios com mais pacientes:")
        resultado = conn.execute("""
            SELECT p.cod_municipio, COALESCE(m.nome, p.cod_municipio) as municipio_nome, COUNT(*) as total 
            FROM pacientes_duckdb p 
            LEFT JOIN municipios m ON p.cod_municipio = m.codigo_ibge
            WHERE p.cod_municipio IS NOT NULL 
            GROUP BY p.cod_municipio, m.nome 
            ORDER BY total DESC 
            LIMIT 10
        """).fetchall()
        
        for codigo, nome, total in resultado:
            print(f"  {nome} ({codigo}): {total:,} pacientes")
        
        # Fechar conexão
        conn.close()
        print("\n✅ Teste concluído com sucesso!")
        
    except Exception as e:
        print(f"❌ Erro: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    testar_municipios()



