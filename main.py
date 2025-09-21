#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
MAIN - SISTEMA COMPLETO
1. Processa pacientes com processar_ultra_rapido.py
2. Salva no bancos_duckdb
3. Executa sistema_ultra_rapido_final.py sem processar pacientes
"""

import subprocess
import sys
import os
import time
from datetime import datetime

class MainSistema:
    """Sistema principal que coordena todo o processamento."""
    
    def __init__(self):
        self.pasta_bancos = 'bancos_duckdb'
        self.banco_pacientes = os.path.join(self.pasta_bancos, 'pacientes_ultra_novo.db')
        self.banco_principal = os.path.join(self.pasta_bancos, 'sistema_principal.db')
    
    def criar_pasta_bancos(self):
        """Cria pasta bancos_duckdb se não existir."""
        if not os.path.exists(self.pasta_bancos):
            os.makedirs(self.pasta_bancos)
            print(f"Pasta criada: {self.pasta_bancos}")
    
    def executar_processar_ultra_rapido(self):
        """Executa o processar_ultra_rapido.py."""
        print("=" * 80)
        print("FASE 1: PROCESSANDO PACIENTES COM ULTRA RAPIDO")
        print("=" * 80)
        
        try:
            print("Executando processar_ultra_rapido.py...")
            result = subprocess.run([
                sys.executable, 'processar_ultra_rapido.py'
            ], capture_output=True, text=True, timeout=1800)  # 30 minutos
            
            if result.returncode == 0:
                print("✅ processar_ultra_rapido.py executado com sucesso!")
                print("📊 Output:", result.stdout[-500:])  # Últimas 500 chars
                
                # Mover o banco para bancos_duckdb
                if os.path.exists('pacientes_ultra_novo.db'):
                    import shutil
                    shutil.move('pacientes_ultra_novo.db', self.banco_pacientes)
                    print(f"✅ Banco movido para: {self.banco_pacientes}")
                
                return True
            else:
                print("❌ Erro no processar_ultra_rapido.py:")
                print(result.stderr)
                return False
                
        except subprocess.TimeoutExpired:
            print("❌ Timeout no processar_ultra_rapido.py")
            return False
        except Exception as e:
            print(f"❌ Erro ao executar processar_ultra_rapido.py: {e}")
            return False
    
    def migrar_pacientes_para_duckdb(self):
        """Migra pacientes do SQLite para DuckDB."""
        print("=" * 80)
        print("FASE 2: MIGRANDO PACIENTES PARA DUCKDB")
        print("=" * 80)
        
        try:
            print("Executando migração de pacientes...")
            result = subprocess.run([
                sys.executable, 'migrar_pacientes_final.py'
            ], capture_output=True, text=True, timeout=1800)  # 30 minutos
            
            if result.returncode == 0:
                print("✅ Migração de pacientes executada com sucesso!")
                print("📊 Output:", result.stdout[-500:])  # Últimas 500 chars
                return True
            else:
                print("❌ Erro na migração de pacientes:")
                print(result.stderr)
                return False
                
        except subprocess.TimeoutExpired:
            print("❌ Timeout na migração de pacientes")
            return False
        except Exception as e:
            print(f"❌ Erro ao executar migração de pacientes: {e}")
            return False
    
    def executar_sistema_ultra_rapido_final(self):
        """Executa o sistema_ultra_rapido_final.py modificado."""
        print("=" * 80)
        print("FASE 3: EXECUTANDO SISTEMA ULTRA RAPIDO FINAL")
        print("=" * 80)
        
        try:
            print("Executando sistema_ultra_rapido_final.py...")
            result = subprocess.run([
                sys.executable, 'sistema_ultra_rapido_final.py'
            ], capture_output=True, text=True, timeout=1800)  # 30 minutos
            
            if result.returncode == 0:
                print("✅ sistema_ultra_rapido_final.py executado com sucesso!")
                print("📊 Output:", result.stdout[-1000:])  # Últimas 1000 chars
                return True
            else:
                print("❌ Erro no sistema_ultra_rapido_final.py:")
                print(result.stderr)
                return False
                
        except subprocess.TimeoutExpired:
            print("❌ Timeout no sistema_ultra_rapido_final.py")
            return False
        except Exception as e:
            print(f"❌ Erro ao executar sistema_ultra_rapido_final.py: {e}")
            return False
    
    def executar_sistema_completo(self):
        """Executa o sistema completo."""
        print("🚀 INICIANDO SISTEMA COMPLETO")
        print(f"⏰ Início: {datetime.now().strftime('%H:%M:%S')}")
        print("=" * 80)
        
        inicio_total = time.time()
        
        try:
            # 1. Criar pasta bancos_duckdb
            self.criar_pasta_bancos()
            
            # 2. Executar processar_ultra_rapido.py
            if not self.executar_processar_ultra_rapido():
                print("❌ FALHA NA FASE 1 - Abortando")
                return False
            
            # 3. Migrar pacientes para DuckDB
            if not self.migrar_pacientes_para_duckdb():
                print("❌ FALHA NA FASE 2 - Abortando")
                return False
            
            # 4. Executar sistema_ultra_rapido_final.py
            if not self.executar_sistema_ultra_rapido_final():
                print("❌ FALHA NA FASE 3 - Abortando")
                return False
            
            fim_total = time.time()
            tempo_total = fim_total - inicio_total
            
            print("=" * 80)
            print("🎉 SISTEMA COMPLETO EXECUTADO COM SUCESSO!")
            print(f"⏱️ Tempo total: {tempo_total:.1f} segundos ({tempo_total/60:.1f} minutos)")
            print(f"📁 Banco principal: {self.banco_principal}")
            print(f"📁 Banco pacientes: {self.banco_pacientes}")
            print("=" * 80)
            
            return True
            
        except Exception as e:
            print(f"❌ Erro no sistema completo: {e}")
            return False

if __name__ == "__main__":
    sistema = MainSistema()
    sucesso = sistema.executar_sistema_completo()
    
    if sucesso:
        print("✅ SISTEMA FINALIZADO COM SUCESSO!")
        sys.exit(0)
    else:
        print("❌ SISTEMA FALHOU!")
        sys.exit(1)
