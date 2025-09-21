#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script para investigar a diferença entre códigos de municípios
"""

import duckdb
import os

def investigar_codigos():
    """Investiga os códigos de municípios."""
    
    banco_duckdb = 'pacientes_duckdb.db'
    
    try:
        conn = duckdb.connect(banco_duckdb)
        
        print("🔍 INVESTIGAÇÃO DOS CÓDIGOS DE MUNICÍPIOS")
        print("=" * 50)
        
        # Verificar códigos dos pacientes
        print("\n📊 Códigos dos pacientes (amostra):")
        resultado = conn.execute("""
            SELECT cod_municipio, COUNT(*) as total 
            FROM pacientes_duckdb 
            WHERE cod_municipio IS NOT NULL 
            GROUP BY cod_municipio 
            ORDER BY total DESC 
            LIMIT 20
        """).fetchall()
        
        for codigo, total in resultado:
            print(f"  {codigo}: {total:,} pacientes")
        
        # Verificar códigos dos municípios
        print("\n🏙️ Códigos dos municípios (amostra):")
        resultado = conn.execute("""
            SELECT codigo_ibge, nome 
            FROM municipios 
            ORDER BY codigo_ibge 
            LIMIT 20
        """).fetchall()
        
        for codigo, nome in resultado:
            print(f"  {codigo}: {nome}")
        
        # Verificar se há algum padrão
        print("\n🔍 Verificando padrões:")
        
        # Verificar se os códigos dos pacientes são substrings dos códigos IBGE
        print("\nTestando se códigos dos pacientes são substrings dos códigos IBGE:")
        resultado = conn.execute("""
            SELECT DISTINCT p.cod_municipio, m.codigo_ibge, m.nome
            FROM pacientes_duckdb p 
            CROSS JOIN municipios m 
            WHERE p.cod_municipio IS NOT NULL 
            AND m.codigo_ibge LIKE '%' || p.cod_municipio || '%'
            LIMIT 10
        """).fetchall()
        
        if resultado:
            print("  Encontrados matches:")
            for cod_paciente, cod_ibge, nome in resultado:
                print(f"    {cod_paciente} -> {cod_ibge} ({nome})")
        else:
            print("  Nenhum match encontrado")
        
        # Verificar se há códigos que começam com os mesmos dígitos
        print("\nTestando códigos que começam com os mesmos dígitos:")
        resultado = conn.execute("""
            SELECT DISTINCT p.cod_municipio, m.codigo_ibge, m.nome
            FROM pacientes_duckdb p 
            CROSS JOIN municipios m 
            WHERE p.cod_municipio IS NOT NULL 
            AND m.codigo_ibge LIKE p.cod_municipio || '%'
            LIMIT 10
        """).fetchall()
        
        if resultado:
            print("  Encontrados matches:")
            for cod_paciente, cod_ibge, nome in resultado:
                print(f"    {cod_paciente} -> {cod_ibge} ({nome})")
        else:
            print("  Nenhum match encontrado")
        
        # Verificar se há códigos que terminam com os mesmos dígitos
        print("\nTestando códigos que terminam com os mesmos dígitos:")
        resultado = conn.execute("""
            SELECT DISTINCT p.cod_municipio, m.codigo_ibge, m.nome
            FROM pacientes_duckdb p 
            CROSS JOIN municipios m 
            WHERE p.cod_municipio IS NOT NULL 
            AND m.codigo_ibge LIKE '%' || p.cod_municipio
            LIMIT 10
        """).fetchall()
        
        if resultado:
            print("  Encontrados matches:")
            for cod_paciente, cod_ibge, nome in resultado:
                print(f"    {cod_paciente} -> {cod_ibge} ({nome})")
        else:
            print("  Nenhum match encontrado")
        
        # Verificar se há códigos que são exatamente iguais
        print("\nTestando códigos exatamente iguais:")
        resultado = conn.execute("""
            SELECT DISTINCT p.cod_municipio, m.codigo_ibge, m.nome
            FROM pacientes_duckdb p 
            INNER JOIN municipios m ON p.cod_municipio = m.codigo_ibge
            LIMIT 10
        """).fetchall()
        
        if resultado:
            print("  Encontrados matches exatos:")
            for cod_paciente, cod_ibge, nome in resultado:
                print(f"    {cod_paciente} -> {cod_ibge} ({nome})")
        else:
            print("  Nenhum match exato encontrado")
        
        # Verificar se há códigos que são similares (diferença de 1 dígito)
        print("\nTestando códigos similares (diferença de 1 dígito):")
        resultado = conn.execute("""
            SELECT DISTINCT p.cod_municipio, m.codigo_ibge, m.nome
            FROM pacientes_duckdb p 
            CROSS JOIN municipios m 
            WHERE p.cod_municipio IS NOT NULL 
            AND LENGTH(p.cod_municipio) = LENGTH(m.codigo_ibge)
            AND (
                p.cod_municipio LIKE SUBSTR(m.codigo_ibge, 1, LENGTH(m.codigo_ibge)-1) || '%' OR
                p.cod_municipio LIKE '%' || SUBSTR(m.codigo_ibge, 2, LENGTH(m.codigo_ibge)-1)
            )
            LIMIT 10
        """).fetchall()
        
        if resultado:
            print("  Encontrados matches similares:")
            for cod_paciente, cod_ibge, nome in resultado:
                print(f"    {cod_paciente} -> {cod_ibge} ({nome})")
        else:
            print("  Nenhum match similar encontrado")
        
        conn.close()
        
    except Exception as e:
        print(f"❌ Erro: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    investigar_codigos()



