#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Teste simples do DuckDB
"""

import duckdb
import os

def testar_duckdb():
    """Testa o DuckDB com consultas simples."""
    
    banco_duckdb = 'pacientes_duckdb.db'
    
    if not os.path.exists(banco_duckdb):
        print(f"❌ Banco DuckDB não encontrado: {banco_duckdb}")
        return
    
    try:
        # Conectar ao DuckDB
        conn = duckdb.connect(banco_duckdb)
        print(f"✅ Conectado ao DuckDB: {banco_duckdb}")
        
        # Contar total de pacientes
        resultado = conn.execute("SELECT COUNT(*) FROM pacientes_duckdb").fetchone()
        total = resultado[0]
        print(f"\n📊 Total de pacientes: {total:,}")
        
        # Estatísticas por gênero
        print("\n📈 Por Gênero:")
        resultado = conn.execute("""
            SELECT genero, COUNT(*) as total 
            FROM pacientes_duckdb 
            WHERE genero IS NOT NULL 
            GROUP BY genero 
            ORDER BY total DESC
        """).fetchall()
        
        for genero, total in resultado:
            print(f"  {genero}: {total:,}")
        
        # Estatísticas por convênio
        print("\n🏥 Por Convênio:")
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
        print("\n🔬 Top 10 CID-10:")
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
        
        # Buscar um paciente de exemplo
        print("\n🔍 Exemplo de paciente:")
        resultado = conn.execute("""
            SELECT codigo, cpf, nome_completo, genero, convenio, cid_10
            FROM pacientes_duckdb 
            LIMIT 1
        """).fetchone()
        
        if resultado:
            codigo, cpf, nome, genero, convenio, cid = resultado
            print(f"  Código: {codigo}")
            print(f"  CPF: {cpf or 'N/A'}")
            print(f"  Nome: {nome or 'N/A'}")
            print(f"  Gênero: {genero or 'N/A'}")
            print(f"  Convênio: {convenio or 'N/A'}")
            print(f"  CID-10: {cid or 'N/A'}")
        
        # Fechar conexão
        conn.close()
        print("\n✅ Teste concluído com sucesso!")
        
    except Exception as e:
        print(f"❌ Erro: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    testar_duckdb()
