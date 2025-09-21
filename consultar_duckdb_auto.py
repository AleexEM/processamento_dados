#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Consultor DuckDB automático - executa todas as consultas automaticamente
"""

import duckdb
import os

def consultar_duckdb_automatico():
    """Executa consultas automáticas no DuckDB."""
    
    banco_duckdb = 'pacientes_duckdb.db'
    
    if not os.path.exists(banco_duckdb):
        print(f"❌ Banco DuckDB não encontrado: {banco_duckdb}")
        return
    
    try:
        # Conectar ao DuckDB
        conn = duckdb.connect(banco_duckdb)
        print(f"✅ Conectado ao DuckDB: {banco_duckdb}")
        
        print("\n" + "="*60)
        print("ESTATÍSTICAS GERAIS - DUCKDB")
        print("="*60)
        
        # Total de pacientes
        resultado = conn.execute("SELECT COUNT(*) FROM pacientes_duckdb").fetchone()
        total = resultado[0]
        print(f"Total de pacientes: {total:,}")
        
        # Por gênero
        print("\nPor Gênero:")
        resultado = conn.execute("""
            SELECT genero, COUNT(*) as total 
            FROM pacientes_duckdb 
            WHERE genero IS NOT NULL 
            GROUP BY genero 
            ORDER BY total DESC
        """).fetchall()
        
        for genero, total in resultado:
            print(f"  {genero}: {total:,}")
        
        # Por convênio
        print("\nPor Convênio:")
        resultado = conn.execute("""
            SELECT convenio, COUNT(*) as total 
            FROM pacientes_duckdb 
            WHERE convenio IS NOT NULL 
            GROUP BY convenio 
            ORDER BY total DESC
        """).fetchall()
        
        for convenio, total in resultado:
            print(f"  {convenio}: {total:,}")
        
        # Top 10 CID-10
        print("\nTop 10 CID-10:")
        resultado = conn.execute("""
            SELECT cid_10, COUNT(*) as total 
            FROM pacientes_duckdb 
            WHERE cid_10 IS NOT NULL AND cid_10 != '' 
            GROUP BY cid_10 
            ORDER BY total DESC 
            LIMIT 10
        """).fetchall()
        
        for cid, total in resultado:
            print(f"  {cid}: {total:,}")
        
        print("\n" + "="*60)
        print("ANÁLISES AVANÇADAS - DUCKDB")
        print("="*60)
        
        # Top 20 Municípios
        print("\nTop 20 Municípios:")
        resultado = conn.execute("""
            SELECT cod_municipio, COUNT(*) as total 
            FROM pacientes_duckdb 
            WHERE cod_municipio IS NOT NULL 
            GROUP BY cod_municipio 
            ORDER BY total DESC 
            LIMIT 20
        """).fetchall()
        
        print(f"{'Código Município':<15} {'Total':<15}")
        print("-" * 30)
        for municipio, total in resultado:
            print(f"{municipio:<15} {total:<15,}")
        
        # Análise de CPFs
        print("\nAnálise de CPFs:")
        resultado = conn.execute("""
            SELECT 
                COUNT(*) as total_cpfs,
                COUNT(DISTINCT cpf) as cpfs_unicos,
                COUNT(*) - COUNT(DISTINCT cpf) as cpfs_duplicados
            FROM pacientes_duckdb 
            WHERE cpf IS NOT NULL
        """).fetchone()
        
        total_cpfs, cpfs_unicos, cpfs_duplicados = resultado
        print(f"Total de CPFs: {total_cpfs:,}")
        print(f"CPFs únicos: {cpfs_unicos:,}")
        print(f"CPFs duplicados: {cpfs_duplicados:,}")
        
        # Análise de códigos
        print("\nAnálise de Códigos:")
        resultado = conn.execute("""
            SELECT 
                COUNT(*) as total_codigos,
                COUNT(DISTINCT codigo) as codigos_unicos,
                COUNT(*) - COUNT(DISTINCT codigo) as codigos_duplicados
            FROM pacientes_duckdb 
            WHERE codigo IS NOT NULL
        """).fetchone()
        
        total_codigos, codigos_unicos, codigos_duplicados = resultado
        print(f"Total de códigos: {total_codigos:,}")
        print(f"Códigos únicos: {codigos_unicos:,}")
        print(f"Códigos duplicados: {codigos_duplicados:,}")
        
        print("\n" + "="*60)
        print("EXEMPLOS DE PACIENTES")
        print("="*60)
        
        # Buscar alguns pacientes de exemplo
        print("\nPrimeiros 5 pacientes:")
        resultado = conn.execute("""
            SELECT codigo, cpf, nome_completo, genero, convenio, cid_10
            FROM pacientes_duckdb 
            LIMIT 5
        """).fetchall()
        
        for i, paciente in enumerate(resultado, 1):
            codigo, cpf, nome, genero, convenio, cid = paciente
            print(f"\nPaciente {i}:")
            print(f"  Código: {codigo}")
            print(f"  CPF: {cpf or 'N/A'}")
            print(f"  Nome: {nome or 'N/A'}")
            print(f"  Gênero: {genero or 'N/A'}")
            print(f"  Convênio: {convenio or 'N/A'}")
            print(f"  CID-10: {cid or 'N/A'}")
        
        # Fechar conexão
        conn.close()
        print("\n✅ Consultas concluídas com sucesso!")
        
    except Exception as e:
        print(f"❌ Erro: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    consultar_duckdb_automatico()
