#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Aplicação Web para Consulta de Pacientes
Interface web moderna para consultar o banco DuckDB
"""

from flask import Flask, render_template, request, jsonify, redirect, url_for
import duckdb
import os
import json
from datetime import datetime

app = Flask(__name__)

class ConsultorWeb:
    """Consultor web para DuckDB."""
    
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
    
    def buscar_pacientes(self, filtros=None, pagina=1, limite=50):
        """Busca pacientes com filtros."""
        if not self.conn:
            return [], 0
        
        try:
            # Construir query base com JOIN para municípios
            query = """
                SELECT p.id, p.codigo, p.cpf, p.nome_completo, p.genero, 
                       p.cod_municipio, 
                       CASE 
                           WHEN m.nome IS NOT NULL THEN m.nome
                           ELSE 'Código ' || p.cod_municipio
                       END as municipio_nome, 
                       p.bairro, p.convenio, p.cid_10
                FROM pacientes_duckdb p 
                LEFT JOIN municipios m ON p.cod_municipio = m.codigo_ibge
                WHERE 1=1
            """
            params = []
            
            # Aplicar filtros
            if filtros:
                if filtros.get('nome'):
                    query += " AND p.nome_completo ILIKE ?"
                    params.append(f"%{filtros['nome']}%")
                
                if filtros.get('cpf'):
                    query += " AND p.cpf LIKE ?"
                    params.append(f"%{filtros['cpf']}%")
                
                if filtros.get('codigo'):
                    query += " AND p.codigo ILIKE ?"
                    params.append(f"%{filtros['codigo']}%")
                
                if filtros.get('genero'):
                    query += " AND p.genero = ?"
                    params.append(filtros['genero'])
                
                if filtros.get('convenio'):
                    query += " AND p.convenio = ?"
                    params.append(filtros['convenio'])
                
                if filtros.get('cid_10'):
                    query += " AND p.cid_10 ILIKE ?"
                    params.append(f"%{filtros['cid_10']}%")
                
                if filtros.get('municipio'):
                    query += " AND p.cod_municipio = ?"
                    params.append(filtros['municipio'])
                
                if filtros.get('bairro'):
                    query += " AND p.bairro ILIKE ?"
                    params.append(f"%{filtros['bairro']}%")
            
            # Contar total
            count_query = f"SELECT COUNT(*) FROM ({query})"
            total = self.conn.execute(count_query, params).fetchone()[0]
            
            # Aplicar paginação
            offset = (pagina - 1) * limite
            query += f" ORDER BY p.nome_completo LIMIT {limite} OFFSET {offset}"
            
            # Executar query
            resultados = self.conn.execute(query, params).fetchall()
            
            # Converter para dicionários
            pacientes = []
            for resultado in resultados:
                paciente = {
                    'id': resultado[0],
                    'codigo': resultado[1],
                    'cpf': resultado[2],
                    'nome_completo': resultado[3],
                    'genero': resultado[4],
                    'cod_municipio': resultado[5],
                    'municipio_nome': resultado[6],
                    'bairro': resultado[7],
                    'convenio': resultado[8],
                    'cid_10': resultado[9]
                }
                pacientes.append(paciente)
            
            return pacientes, total
            
        except Exception as e:
            print(f"Erro na busca: {e}")
            return [], 0
    
    def obter_estatisticas(self):
        """Obtém estatísticas gerais."""
        if not self.conn:
            return {}
        
        try:
            stats = {}
            
            # Total de pacientes
            stats['total'] = self.conn.execute("SELECT COUNT(*) FROM pacientes_duckdb").fetchone()[0]
            
            # Por gênero
            stats['genero'] = dict(self.conn.execute("""
                SELECT genero, COUNT(*) 
                FROM pacientes_duckdb 
                WHERE genero IS NOT NULL 
                GROUP BY genero
            """).fetchall())
            
            # Por convênio
            stats['convenio'] = dict(self.conn.execute("""
                SELECT convenio, COUNT(*) 
                FROM pacientes_duckdb 
                WHERE convenio IS NOT NULL 
                GROUP BY convenio
            """).fetchall())
            
            # Top CID-10
            stats['top_cid10'] = self.conn.execute("""
                SELECT cid_10, COUNT(*) as total 
                FROM pacientes_duckdb 
                WHERE cid_10 IS NOT NULL AND cid_10 != '' 
                GROUP BY cid_10 
                ORDER BY total DESC 
                LIMIT 10
            """).fetchall()
            
            return stats
            
        except Exception as e:
            print(f"Erro nas estatísticas: {e}")
            return {}
    
    def obter_opcoes_filtros(self):
        """Obtém opções para os filtros."""
        if not self.conn:
            return {}
        
        try:
            opcoes = {}
            
            # Gêneros únicos
            opcoes['generos'] = [row[0] for row in self.conn.execute("""
                SELECT DISTINCT genero 
                FROM pacientes_duckdb 
                WHERE genero IS NOT NULL 
                ORDER BY genero
            """).fetchall()]
            
            # Convênios únicos
            opcoes['convenios'] = [row[0] for row in self.conn.execute("""
                SELECT DISTINCT convenio 
                FROM pacientes_duckdb 
                WHERE convenio IS NOT NULL 
                ORDER BY convenio
            """).fetchall()]
            
            # Top municípios com nomes - mostrar códigos que têm correspondência
            opcoes['municipios'] = self.conn.execute("""
                SELECT p.cod_municipio, m.nome as municipio_nome, COUNT(*) as total 
                FROM pacientes_duckdb p 
                INNER JOIN municipios m ON p.cod_municipio = m.codigo_ibge
                WHERE p.cod_municipio IS NOT NULL 
                GROUP BY p.cod_municipio, m.nome 
                ORDER BY total DESC 
                LIMIT 50
            """).fetchall()
            
            # Adicionar códigos sem correspondência com indicação
            opcoes['municipios_sem_nome'] = self.conn.execute("""
                SELECT p.cod_municipio, COUNT(*) as total 
                FROM pacientes_duckdb p 
                LEFT JOIN municipios m ON p.cod_municipio = m.codigo_ibge
                WHERE p.cod_municipio IS NOT NULL AND m.codigo_ibge IS NULL
                GROUP BY p.cod_municipio 
                ORDER BY total DESC 
                LIMIT 20
            """).fetchall()
            
            return opcoes
            
        except Exception as e:
            print(f"Erro nas opções: {e}")
            return {}

# Instância global do consultor
consultor = ConsultorWeb()

@app.route('/')
def index():
    """Página principal."""
    if not consultor.conectar():
        return "Erro ao conectar ao banco de dados", 500
    
    try:
        stats = consultor.obter_estatisticas()
        opcoes = consultor.obter_opcoes_filtros()
        
        return render_template('index.html', stats=stats, opcoes=opcoes)
    finally:
        consultor.desconectar()

@app.route('/api/pacientes')
def api_pacientes():
    """API para buscar pacientes."""
    if not consultor.conectar():
        return jsonify({'error': 'Erro ao conectar ao banco'}), 500
    
    try:
        # Obter parâmetros
        pagina = int(request.args.get('pagina', 1))
        limite = int(request.args.get('limite', 50))
        
        # Obter filtros
        filtros = {
            'nome': request.args.get('nome', '').strip(),
            'cpf': request.args.get('cpf', '').strip(),
            'codigo': request.args.get('codigo', '').strip(),
            'genero': request.args.get('genero', '').strip(),
            'convenio': request.args.get('convenio', '').strip(),
            'cid_10': request.args.get('cid_10', '').strip(),
            'municipio': request.args.get('municipio', '').strip(),
            'bairro': request.args.get('bairro', '').strip()
        }
        
        # Remover filtros vazios
        filtros = {k: v for k, v in filtros.items() if v}
        
        # Buscar pacientes
        pacientes, total = consultor.buscar_pacientes(filtros, pagina, limite)
        
        # Calcular paginação
        total_paginas = (total + limite - 1) // limite
        
        return jsonify({
            'pacientes': pacientes,
            'paginacao': {
                'pagina_atual': pagina,
                'total_paginas': total_paginas,
                'total_registros': total,
                'limite': limite
            }
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        consultor.desconectar()

@app.route('/api/estatisticas')
def api_estatisticas():
    """API para estatísticas."""
    if not consultor.conectar():
        return jsonify({'error': 'Erro ao conectar ao banco'}), 500
    
    try:
        stats = consultor.obter_estatisticas()
        return jsonify(stats)
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    finally:
        consultor.desconectar()

@app.route('/exportar')
def exportar():
    """Exporta dados para CSV."""
    if not consultor.conectar():
        return "Erro ao conectar ao banco de dados", 500
    
    try:
        # Obter filtros
        filtros = {
            'nome': request.args.get('nome', '').strip(),
            'cpf': request.args.get('cpf', '').strip(),
            'genero': request.args.get('genero', '').strip(),
            'convenio': request.args.get('convenio', '').strip()
        }
        
        # Remover filtros vazios
        filtros = {k: v for k, v in filtros.items() if v}
        
        # Construir query
        query = "SELECT * FROM pacientes_duckdb WHERE 1=1"
        params = []
        
        for campo, valor in filtros.items():
            if campo == 'nome':
                query += " AND nome_completo ILIKE ?"
                params.append(f"%{valor}%")
            elif campo == 'cpf':
                query += " AND cpf LIKE ?"
                params.append(f"%{valor}%")
            elif campo == 'genero':
                query += " AND genero = ?"
                params.append(valor)
            elif campo == 'convenio':
                query += " AND convenio = ?"
                params.append(valor)
        
        # Exportar para CSV
        arquivo_csv = f"pacientes_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        consultor.conn.execute(f"COPY ({query}) TO '{arquivo_csv}' WITH CSV HEADER", params)
        
        return f"Dados exportados para: {arquivo_csv}"
        
    except Exception as e:
        return f"Erro na exportação: {e}", 500
    finally:
        consultor.desconectar()

if __name__ == '__main__':
    # Verificar se o banco existe
    if not os.path.exists('pacientes_duckdb.db'):
        print("❌ Banco DuckDB não encontrado!")
        print("Execute primeiro: python migrar_duckdb_final.py")
        exit(1)
    
    print("🚀 Iniciando aplicação web...")
    print("📊 Banco de dados: pacientes_duckdb.db")
    print("🌐 Acesse: http://localhost:5000")
    
    app.run(debug=True, host='0.0.0.0', port=5000)
