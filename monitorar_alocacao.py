import duckdb
import time
import os
from datetime import datetime

def monitorar_progresso():
    """Monitora o progresso do sistema de alocação."""
    banco = 'bancos_duckdb/sistema_principal.db'
    
    if not os.path.exists(banco):
        print("❌ Banco não encontrado!")
        return
    
    try:
        conn = duckdb.connect(banco)
        
        print("🔍 MONITOR DE ALOCAÇÃO")
        print("=" * 50)
        print(f"⏰ {datetime.now().strftime('%H:%M:%S')}")
        print("=" * 50)
        
        # Verificar se a tabela alocacoes existe
        try:
            total_alocacoes = conn.execute("SELECT COUNT(*) FROM alocacoes").fetchone()[0]
            print(f"📊 Total de alocações: {total_alocacoes:,}")
            
            # Alocações por tipo
            por_tipo = conn.execute("""
                SELECT tipo_pessoa, COUNT(*) as total
                FROM alocacoes
                GROUP BY tipo_pessoa
            """).df()
            
            print("\n📈 Alocações por tipo:")
            for _, row in por_tipo.iterrows():
                print(f"   {row['tipo_pessoa']}: {row['total']:,}")
            
            # Distância média
            distancia_media = conn.execute("""
                SELECT AVG(distancia_km) as media
                FROM alocacoes
                WHERE distancia_km IS NOT NULL
            """).fetchone()[0]
            
            if distancia_media:
                print(f"\n📏 Distância média: {distancia_media:.2f} km")
            
            # Últimas alocações
            ultimas = conn.execute("""
                SELECT tipo_pessoa, data_alocacao, distancia_km
                FROM alocacoes
                ORDER BY data_alocacao DESC
                LIMIT 5
            """).df()
            
            print(f"\n🕒 Últimas 5 alocações:")
            for _, row in ultimas.iterrows():
                print(f"   {row['tipo_pessoa']} - {row['data_alocacao']} - {row['distancia_km']:.2f}km")
                
        except Exception as e:
            print(f"❌ Erro ao consultar alocações: {e}")
            print("💡 O sistema pode ainda estar processando...")
        
        conn.close()
        
    except Exception as e:
        print(f"❌ Erro ao conectar: {e}")

if __name__ == "__main__":
    monitorar_progresso()
