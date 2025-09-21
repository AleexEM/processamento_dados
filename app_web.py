from flask import Flask, render_template, request, jsonify
import duckdb
import os
import pandas as pd

app = Flask(__name__)

# Configuração do banco DuckDB
BANCO_DUCKDB = 'bancos_duckdb/sistema_principal.db'

def conectar_banco():
    """Conecta ao banco DuckDB."""
    try:
        if not os.path.exists(BANCO_DUCKDB):
            return None, f"Banco não encontrado: {BANCO_DUCKDB}"
        
        conn = duckdb.connect(BANCO_DUCKDB)
        return conn, None
    except Exception as e:
        return None, f"Erro ao conectar: {str(e)}"

@app.route('/')
def index():
    """Página principal."""
    # Buscar estatísticas básicas
    conn, erro = conectar_banco()
    if erro:
        stats = {
            'total': 0, 
            'tipos': [],
            'genero': {'M': 0, 'F': 0},
            'convenio': {'SIM': 0, 'NAO': 0}
        }
    else:
        try:
            # Total de pessoas
            total_pessoas = conn.execute("SELECT COUNT(*) FROM pessoas").fetchone()[0]
            
            # Por tipo
            tipos = conn.execute("""
                SELECT tipo, COUNT(*) as total 
                FROM pessoas 
                GROUP BY tipo 
                ORDER BY total DESC
            """).df()
            
            # Por gênero
            genero = conn.execute("""
                SELECT genero, COUNT(*) as total 
                FROM pessoas 
                WHERE genero IS NOT NULL
                GROUP BY genero
            """).df()
            genero_dict = {row['genero']: row['total'] for _, row in genero.iterrows()}
            
            # Por convênio
            convenio = conn.execute("""
                SELECT convenio, COUNT(*) as total 
                FROM pessoas 
                WHERE convenio IS NOT NULL
                GROUP BY convenio
            """).df()
            convenio_dict = {row['convenio']: row['total'] for _, row in convenio.iterrows()}
            
            conn.close()
            
            stats = {
                'total': total_pessoas,
                'tipos': tipos.to_dict('records'),
                'genero': genero_dict,
                'convenio': convenio_dict
            }
        except Exception as e:
            print(f"Erro ao buscar estatísticas: {e}")
            stats = {
                'total': 0, 
                'tipos': [],
                'genero': {'M': 0, 'F': 0},
                'convenio': {'SIM': 0, 'NAO': 0}
            }
    
    return render_template('index.html', stats=stats)

@app.route('/api/estatisticas')
def estatisticas():
    """Retorna estatísticas gerais do sistema."""
    conn, erro = conectar_banco()
    if erro:
        return jsonify({'erro': erro}), 500
    
    try:
        # Total de pessoas
        total_pessoas = conn.execute("SELECT COUNT(*) FROM pessoas").fetchone()[0]
        
        # Total por tipo
        tipos = conn.execute("""
            SELECT tipo, COUNT(*) as total 
            FROM pessoas 
            GROUP BY tipo 
            ORDER BY total DESC
        """).df()
        
        # Total por especialidade (apenas médicos)
        especialidades = conn.execute("""
            SELECT especialidade, COUNT(*) as total 
            FROM pessoas 
            WHERE tipo = 'MEDICO' AND especialidade IS NOT NULL
            GROUP BY especialidade 
            ORDER BY total DESC 
            LIMIT 10
        """).df()
        
        conn.close()
        
        return jsonify({
            'total_pessoas': total_pessoas,
            'tipos': tipos.to_dict('records'),
            'especialidades': especialidades.to_dict('records')
        })
    
    except Exception as e:
        conn.close()
        return jsonify({'erro': str(e)}), 500

@app.route('/api/pessoas')
def listar_pessoas():
    """Lista pessoas com paginação."""
    try:
        pagina = int(request.args.get('pagina', 1))
        limite = int(request.args.get('limite', 50))
        tipo = request.args.get('tipo', '')
        busca = request.args.get('busca', '')
        
        print(f"DEBUG: Filtros - pagina={pagina}, limite={limite}, tipo='{tipo}', busca='{busca}'")
        
        offset = (pagina - 1) * limite
        
        conn, erro = conectar_banco()
        if erro:
            print(f"DEBUG: Erro ao conectar: {erro}")
            return jsonify({'erro': erro}), 500
        
        # Construir query
        where_conditions = []
        params = []
        
        if tipo:
            where_conditions.append("tipo = ?")
            params.append(tipo)
        
        if busca:
            where_conditions.append("(nome_completo ILIKE ? OR cpf ILIKE ? OR codigo ILIKE ?)")
            params.extend([f"%{busca}%", f"%{busca}%", f"%{busca}%"])
        
        where_clause = "WHERE " + " AND ".join(where_conditions) if where_conditions else ""
        print(f"DEBUG: where_clause='{where_clause}', params={params}")
        
        # Query principal
        query = f"""
            SELECT p.*, m.nome as municipio_nome
            FROM pessoas p
            LEFT JOIN municipios m ON CAST(p.cod_municipio AS BIGINT) = m.codigo_ibge
            {where_clause}
            ORDER BY p.id
            LIMIT ? OFFSET ?
        """
        params.extend([limite, offset])
        
        pessoas = conn.execute(query, params).df()
        print(f"DEBUG: Encontrados {len(pessoas)} registros")
        
        # Tratar valores NaN/None para JSON
        pessoas = pessoas.fillna('')
        
        # Contar total
        count_query = f"""
            SELECT COUNT(*)
            FROM pessoas p
            LEFT JOIN municipios m ON CAST(p.cod_municipio AS BIGINT) = m.codigo_ibge
            {where_clause}
        """
        total = conn.execute(count_query, params[:-2]).fetchone()[0]
        
        conn.close()
        
        # Converter para dict e tratar valores problemáticos
        pessoas_dict = pessoas.to_dict('records')
        for pessoa in pessoas_dict:
            for key, value in pessoa.items():
                if pd.isna(value) or value is None:
                    pessoa[key] = ''
                elif isinstance(value, (int, float)) and (pd.isna(value) or str(value) == 'nan'):
                    pessoa[key] = ''
        
        return jsonify({
            'pessoas': pessoas_dict,
            'total': int(total),
            'pagina': pagina,
            'limite': limite,
            'total_paginas': int((total + limite - 1) // limite)
        })
    
    except Exception as e:
        return jsonify({'erro': str(e)}), 500

@app.route('/api/medico/<codigo_medico>/hospitais')
def hospitais_medico(codigo_medico):
    """Retorna os 3 hospitais mais próximos do médico em 30km."""
    conn, erro = conectar_banco()
    if erro:
        return jsonify({'erro': erro}), 500
    
    try:
        # Buscar dados do médico
        medico = conn.execute("""
            SELECT p.*, m.latitude as lat_medico, m.longitude as lon_medico
            FROM pessoas p
            LEFT JOIN municipios m ON CAST(p.cod_municipio AS BIGINT) = m.codigo_ibge
            WHERE p.codigo = ? AND p.tipo = 'MEDICO'
        """, [codigo_medico]).fetchone()
        
        if not medico:
            return jsonify({'erro': 'Médico não encontrado'}), 404
        
        # Buscar todos os hospitais (sem filtro de especialidade)
        hospitais = conn.execute("""
            SELECT h.*, h.latitude as lat_hospital, h.longitude as lon_hospital
            FROM hospitais h
            WHERE h.latitude IS NOT NULL 
            AND h.longitude IS NOT NULL
        """)
        
        hospitais_df = hospitais.df()
        
        if len(hospitais_df) == 0:
            return jsonify({'hospitais': [], 'medico': dict(zip([col[0] for col in conn.description], medico))})
        
        # Calcular distâncias
        def calcular_distancia(lat1, lon1, lat2, lon2):
            from math import radians, cos, sin, asin, sqrt
            if pd.isna(lat1) or pd.isna(lon1) or pd.isna(lat2) or pd.isna(lon2):
                return float('inf')
            
            lat1, lon1, lat2, lon2 = map(radians, [lat1, lon1, lat2, lon2])
            dlat = lat2 - lat1
            dlon = lon2 - lon1
            a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
            c = 2 * asin(sqrt(a))
            r = 6371
            return c * r
        
        hospitais_df['distancia_km'] = hospitais_df.apply(
            lambda h: calcular_distancia(
                medico[9], medico[10],  # lat_medico, lon_medico
                h['lat_hospital'], h['lon_hospital']
            ), axis=1
        )
        
        # Filtrar por distância máxima (30km) e pegar os 3 mais próximos
        hospitais_proximos = hospitais_df[
            hospitais_df['distancia_km'] <= 30
        ].sort_values('distancia_km').head(3)
        
        conn.close()
        
        return jsonify({
            'medico': {
                'codigo': medico[1],
                'nome': medico[3],
                'especialidade': medico[11],  # índice correto da especialidade
                'municipio': medico[6]
            },
            'hospitais': hospitais_proximos.to_dict('records')
        })
    
    except Exception as e:
        conn.close()
        return jsonify({'erro': str(e)}), 500

if __name__ == '__main__':
    print("=" * 60)
    print("SISTEMA DE ALOCAÇÃO - INTERFACE WEB")
    print("=" * 60)
    print(f"Banco de dados: {BANCO_DUCKDB}")
    print(f"Status: {'OK' if os.path.exists(BANCO_DUCKDB) else 'ERRO - Banco não encontrado'}")
    print("=" * 60)
    print("Acesse: http://localhost:5000")
    print("=" * 60)
    
    app.run(debug=True, host='0.0.0.0', port=5000)