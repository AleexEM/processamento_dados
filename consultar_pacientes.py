#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script simples para consultar dados dos pacientes
"""

import sqlite3
import sys
from datetime import datetime

def consultar_pacientes():
    """Consulta dados dos pacientes."""
    banco_dados = 'pacientes_ultra.db'
    
    if not os.path.exists(banco_dados):
        print(f"❌ Banco não encontrado: {banco_dados}")
        return
    
    try:
        conn = sqlite3.connect(banco_dados)
        cursor = conn.cursor()
        
        print("🔍 CONSULTOR DE PACIENTES")
        print("=" * 50)
        
        while True:
            print("\nOpções:")
            print("1. Estatísticas gerais")
            print("2. Buscar paciente")
            print("3. Relatório por gênero")
            print("4. Relatório por CID-10")
            print("0. Sair")
            
            opcao = input("\nEscolha uma opção: ").strip()
            
            if opcao == "0":
                break
            elif opcao == "1":
                # Estatísticas gerais
                cursor.execute("SELECT COUNT(*) FROM pacientes_ultra")
                total = cursor.fetchone()[0]
                print(f"\n📊 Total de pacientes: {total:,}")
                
                cursor.execute("SELECT genero, COUNT(*) FROM pacientes_ultra WHERE genero IS NOT NULL GROUP BY genero")
                print("\nPor gênero:")
                for genero, count in cursor.fetchall():
                    print(f"  {genero}: {count:,}")
                
                cursor.execute("SELECT convenio, COUNT(*) FROM pacientes_ultra WHERE convenio IS NOT NULL GROUP BY convenio")
                print("\nPor convênio:")
                for convenio, count in cursor.fetchall():
                    print(f"  {convenio}: {count:,}")
            
            elif opcao == "2":
                # Buscar paciente
                termo = input("Digite nome, CPF ou código: ").strip()
                if termo:
                    cursor.execute("""
                        SELECT codigo, cpf, nome_completo, genero, cod_municipio, bairro, convenio, cid_10
                        FROM pacientes_ultra 
                        WHERE nome_completo LIKE ? OR cpf LIKE ? OR codigo LIKE ?
                        LIMIT 10
                    """, (f'%{termo}%', f'%{termo}%', f'%{termo}%'))
                    
                    resultados = cursor.fetchall()
                    if resultados:
                        print(f"\nEncontrados {len(resultados)} pacientes:")
                        for paciente in resultados:
                            codigo, cpf, nome, genero, municipio, bairro, convenio, cid = paciente
                            print(f"\nCódigo: {codigo}")
                            print(f"CPF: {cpf or 'N/A'}")
                            print(f"Nome: {nome or 'N/A'}")
                            print(f"Gênero: {genero or 'N/A'}")
                            print(f"Município: {municipio or 'N/A'}")
                            print(f"Bairro: {bairro or 'N/A'}")
                            print(f"Convênio: {convenio or 'N/A'}")
                            print(f"CID-10: {cid or 'N/A'}")
                            print("-" * 40)
                    else:
                        print("Nenhum paciente encontrado.")
            
            elif opcao == "3":
                # Relatório por gênero
                cursor.execute("""
                    SELECT genero, COUNT(*) as total 
                    FROM pacientes_ultra 
                    WHERE genero IS NOT NULL 
                    GROUP BY genero 
                    ORDER BY total DESC
                """)
                print("\nRelatório por Gênero:")
                print(f"{'Gênero':<10} {'Total':<15}")
                print("-" * 25)
                for genero, total in cursor.fetchall():
                    print(f"{genero:<10} {total:<15,}")
            
            elif opcao == "4":
                # Relatório por CID-10
                cursor.execute("""
                    SELECT cid_10, COUNT(*) as total 
                    FROM pacientes_ultra 
                    WHERE cid_10 IS NOT NULL AND cid_10 != '' 
                    GROUP BY cid_10 
                    ORDER BY total DESC 
                    LIMIT 20
                """)
                print("\nTop 20 CID-10:")
                print(f"{'CID-10':<10} {'Total':<15}")
                print("-" * 25)
                for cid, total in cursor.fetchall():
                    print(f"{cid:<10} {total:<15,}")
            
            else:
                print("Opção inválida.")
    
    except Exception as e:
        print(f"❌ Erro: {e}")
    finally:
        if 'conn' in locals():
            conn.close()

if __name__ == "__main__":
    consultar_pacientes()
