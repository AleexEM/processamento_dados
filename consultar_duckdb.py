#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script para consultar dados no DuckDB com análises avançadas
DuckDB é muito mais rápido para consultas complexas e análises
"""

import duckdb
import sys
import os
from datetime import datetime

class ConsultorDuckDB:
    """Consultor avançado para DuckDB."""
    
    def __init__(self, banco_duckdb: str = 'pacientes_duckdb.db'):
        self.banco_duckdb = banco_duckdb
        self.conn = None
        
    def conectar(self):
        """Conecta ao DuckDB."""
        try:
            self.conn = duckdb.connect(self.banco_duckdb)
            print(f"✅ Conectado ao DuckDB: {self.banco_duckdb}")
        except Exception as e:
            print(f"❌ Erro ao conectar: {e}")
            sys.exit(1)
    
    def desconectar(self):
        """Desconecta do DuckDB."""
        if self.conn:
            self.conn.close()
    
    def estatisticas_gerais(self):
        """Estatísticas gerais com DuckDB."""
        print("\n" + "="*60)
        print("ESTATÍSTICAS GERAIS - DUCKDB")
        print("="*60)
        
        # Total de pacientes
        resultado = self.conn.execute("SELECT COUNT(*) FROM pacientes_duckdb").fetchone()
        total = resultado[0]
        print(f"Total de pacientes: {total:,}")
        
        # Por gênero
        print("\nPor Gênero:")
        resultado = self.conn.execute("""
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
        resultado = self.conn.execute("""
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
        resultado = self.conn.execute("""
            SELECT cid_10, COUNT(*) as total 
            FROM pacientes_duckdb 
            WHERE cid_10 IS NOT NULL AND cid_10 != '' 
            GROUP BY cid_10 
            ORDER BY total DESC 
            LIMIT 10
        """).fetchall()
        
        for cid, total in resultado:
            print(f"  {cid}: {total:,}")
    
    def analise_avancada(self):
        """Análises avançadas com DuckDB."""
        print("\n" + "="*60)
        print("ANÁLISES AVANÇADAS - DUCKDB")
        print("="*60)
        
        # Distribuição por município
        print("\nTop 20 Municípios:")
        resultado = self.conn.execute("""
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
        resultado = self.conn.execute("""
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
        resultado = self.conn.execute("""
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
    
    def consultas_rapidas(self):
        """Consultas rápidas com DuckDB."""
        print("\n" + "="*60)
        print("CONSULTAS RÁPIDAS - DUCKDB")
        print("="*60)
        
        # Buscar paciente
        termo = input("Digite nome, CPF ou código para buscar: ").strip()
        if termo:
            resultado = self.conn.execute("""
                SELECT codigo, cpf, nome_completo, genero, cod_municipio, bairro, convenio, cid_10
                FROM pacientes_duckdb 
                WHERE nome_completo ILIKE ? OR cpf LIKE ? OR codigo LIKE ?
                ORDER BY nome_completo
                LIMIT 10
            """, (f'%{termo}%', f'%{termo}%', f'%{termo}%')).fetchall()
            
            if resultado:
                print(f"\nEncontrados {len(resultado)} pacientes:")
                for paciente in resultado:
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
    
    def exportar_dados(self):
        """Exporta dados para diferentes formatos."""
        print("\n" + "="*60)
        print("EXPORTAR DADOS - DUCKDB")
        print("="*60)
        
        print("Formatos disponíveis:")
        print("1. CSV")
        print("2. Parquet")
        print("3. JSON")
        
        opcao = input("Escolha um formato: ").strip()
        
        if opcao == "1":
            arquivo = "pacientes_exportado.csv"
            self.conn.execute(f"COPY pacientes_duckdb TO '{arquivo}' (HEADER, DELIMITER ',')")
            print(f"✅ Dados exportados para: {arquivo}")
            
        elif opcao == "2":
            arquivo = "pacientes_exportado.parquet"
            self.conn.execute(f"COPY pacientes_duckdb TO '{arquivo}' (FORMAT PARQUET)")
            print(f"✅ Dados exportados para: {arquivo}")
            
        elif opcao == "3":
            arquivo = "pacientes_exportado.json"
            self.conn.execute(f"COPY pacientes_duckdb TO '{arquivo}' (FORMAT JSON)")
            print(f"✅ Dados exportados para: {arquivo}")
            
        else:
            print("Formato inválido.")
    
    def menu_interativo(self):
        """Menu interativo."""
        while True:
            print("\n" + "="*60)
            print("CONSULTOR DUCKDB - ANÁLISES AVANÇADAS")
            print("="*60)
            print("1. Estatísticas gerais")
            print("2. Análises avançadas")
            print("3. Consultas rápidas")
            print("4. Exportar dados")
            print("0. Sair")
            print("-" * 60)
            
            opcao = input("Escolha uma opção: ").strip()
            
            if opcao == "0":
                break
            elif opcao == "1":
                self.estatisticas_gerais()
            elif opcao == "2":
                self.analise_avancada()
            elif opcao == "3":
                self.consultas_rapidas()
            elif opcao == "4":
                self.exportar_dados()
            else:
                print("Opção inválida.")
            
            input("\nPressione Enter para continuar...")

def main():
    """Função principal."""
    banco_duckdb = 'pacientes_duckdb.db'
    
    if not os.path.exists(banco_duckdb):
        print(f"❌ Banco DuckDB não encontrado: {banco_duckdb}")
        print("Execute primeiro o migrar_para_duckdb.py")
        return
    
    print("🚀 CONSULTOR DUCKDB - ANÁLISES AVANÇADAS")
    print("⚡ DuckDB é muito mais rápido para consultas complexas")
    print()
    
    consultor = ConsultorDuckDB(banco_duckdb)
    
    try:
        consultor.conectar()
        consultor.menu_interativo()
    except KeyboardInterrupt:
        print("\n\nOperação cancelada.")
    except Exception as e:
        print(f"❌ Erro: {e}")
    finally:
        consultor.desconectar()

if __name__ == "__main__":
    main()
