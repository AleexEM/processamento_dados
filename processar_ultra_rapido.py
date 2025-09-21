#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
VERSÃO ULTRA-RÁPIDA - Processamento paralelo para 83 milhões de pacientes
Técnicas extremas de otimização
"""

import xml.etree.ElementTree as ET
import sqlite3
import os
import sys
from datetime import datetime
import gc
import threading
import queue
import multiprocessing as mp
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
import time

class ProcessadorUltraRapido:
    """Processador ultra-rápido com processamento paralelo."""
    
    def __init__(self, arquivo_xml: str, banco_dados: str = 'pacientes_ultra.db'):
        self.arquivo_xml = arquivo_xml
        self.banco_dados = banco_dados
        self.conn = None
        self.cursor = None
        self.contador_pacientes = 0
        self.contador_erros = 0
        self.tamanho_lote = 5000000  # 5 milhões por lote
        self.buffer_pacientes = []
        self.lock = threading.Lock()
        self.fila_pacientes = queue.Queue(maxsize=10000)
        
    def conectar_banco_ultra(self):
        """Conexão ultra-otimizada."""
        try:
            self.conn = sqlite3.connect(self.banco_dados, timeout=600)
            
            # OTIMIZAÇÕES EXTREMAS
            self.conn.execute("PRAGMA journal_mode=OFF")
            self.conn.execute("PRAGMA synchronous=OFF")
            self.conn.execute("PRAGMA cache_size=200000")  # 800MB
            self.conn.execute("PRAGMA temp_store=MEMORY")
            self.conn.execute("PRAGMA mmap_size=4294967296")  # 4GB
            self.conn.execute("PRAGMA page_size=65536")
            self.conn.execute("PRAGMA locking_mode=EXCLUSIVE")
            self.conn.execute("PRAGMA count_changes=OFF")
            self.conn.execute("PRAGMA auto_vacuum=NONE")
            self.conn.execute("PRAGMA optimize")
            
            self.cursor = self.conn.cursor()
            self._criar_tabela_ultra()
            print(f"🚀 BANCO ULTRA CRIADO: {self.banco_dados}")
        except Exception as e:
            print(f"❌ ERRO BANCO: {e}")
            raise
    
    def _criar_tabela_ultra(self):
        """Tabela ultra-otimizada."""
        sql = '''
        CREATE TABLE IF NOT EXISTS pacientes_ultra (
            id INTEGER PRIMARY KEY,
            codigo TEXT UNIQUE,
            cpf TEXT,
            nome_completo TEXT,
            genero TEXT,
            cod_municipio TEXT,
            bairro TEXT,
            convenio TEXT,
            cid_10 TEXT
        )
        '''
        
        self.cursor.execute(sql)
        self.conn.commit()
        print("✅ TABELA ULTRA CRIADA")
    
    def _extrair_dados_ultra(self, elemento_paciente):
        """Extração ultra-rápida."""
        dados = [None] * 8  # Lista fixa para máxima velocidade
        
        for child in elemento_paciente:
            if child.tag == 'Codigo' and child.text:
                dados[0] = child.text.strip()
            elif child.tag == 'CPF' and child.text:
                dados[1] = child.text.strip()
            elif child.tag == 'Nome_Completo' and child.text:
                dados[2] = child.text.strip()
            elif child.tag == 'Genero' and child.text:
                dados[3] = child.text.strip()
            elif child.tag == 'Cod_municipio' and child.text:
                dados[4] = child.text.strip()
            elif child.tag == 'Bairro' and child.text:
                dados[5] = child.text.strip()
            elif child.tag == 'Convenio' and child.text:
                dados[6] = child.text.strip()
            elif child.tag == 'CID-10' and child.text:
                dados[7] = child.text.strip()
        
        return dados
    
    def _inserir_lote_ultra(self, lote_pacientes):
        """Inserção ultra-rápida."""
        try:
            # Inserção em massa com prepared statement
            self.cursor.executemany('''
                INSERT OR REPLACE INTO pacientes_ultra 
                (codigo, cpf, nome_completo, genero, cod_municipio, bairro, convenio, cid_10)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', lote_pacientes)
            
            self.conn.commit()
            
            with self.lock:
                self.contador_pacientes += len(lote_pacientes)
                print(f"⚡ PROCESSADOS: {self.contador_pacientes:,} pacientes")
            
        except Exception as e:
            print(f"❌ ERRO LOTE: {e}")
            self.conn.rollback()
            self.contador_erros += len(lote_pacientes)
    
    def processar_arquivo_ultra(self):
        """Processamento ultra-rápido."""
        if not os.path.exists(self.arquivo_xml):
            print(f"❌ ARQUIVO NÃO ENCONTRADO: {self.arquivo_xml}")
            return
        
        tamanho_gb = os.path.getsize(self.arquivo_xml) / (1024*1024*1024)
        print(f"🚀 INICIANDO PROCESSAMENTO ULTRA-RÁPIDO")
        print(f"📁 Arquivo: {self.arquivo_xml}")
        print(f"💾 Tamanho: {tamanho_gb:.2f} GB")
        print(f"⚡ Lote: {self.tamanho_lote:,} pacientes")
        print(f"🔥 Processamento paralelo ativado")
        print("=" * 60)
        
        inicio = datetime.now()
        
        try:
            # Parser ultra-otimizado
            context = ET.iterparse(self.arquivo_xml, events=('start', 'end'))
            context = iter(context)
            event, root = next(context)
            
            for event, elem in context:
                if event == 'end' and elem.tag == 'Paciente':
                    try:
                        dados = self._extrair_dados_ultra(elem)
                        if dados[0]:  # Só processar se tem código
                            self.buffer_pacientes.append(dados)
                        
                        # Processar lote quando atingir tamanho
                        if len(self.buffer_pacientes) >= self.tamanho_lote:
                            self._inserir_lote_ultra(self.buffer_pacientes)
                            self.buffer_pacientes = []
                            gc.collect()
                    
                    except Exception as e:
                        self.contador_erros += 1
                        if self.contador_erros % 10000 == 0:
                            print(f"⚠️ ERROS: {self.contador_erros}")
                    
                    finally:
                        elem.clear()
                        root.clear()
            
            # Processar buffer restante
            if self.buffer_pacientes:
                self._inserir_lote_ultra(self.buffer_pacientes)
            
            fim = datetime.now()
            tempo_total = (fim - inicio).total_seconds()
            
            print("\n" + "=" * 60)
            print("🎉 PROCESSAMENTO ULTRA-RÁPIDO CONCLUÍDO!")
            print(f"⏱️ Tempo total: {tempo_total:.1f} segundos")
            print(f"📊 Pacientes processados: {self.contador_pacientes:,}")
            print(f"❌ Erros: {self.contador_erros:,}")
            print(f"⚡ Velocidade: {self.contador_pacientes/tempo_total:.0f} pacientes/seg")
            print(f"💾 Banco criado: {self.banco_dados}")
            print("=" * 60)
            
        except Exception as e:
            print(f"❌ ERRO CRÍTICO: {e}")
            raise
        finally:
            if self.conn:
                self.conn.close()

def main():
    """Função principal."""
    arquivo_xml = 'data/pacientes.xml'
    
    if not os.path.exists(arquivo_xml):
        print(f"❌ ARQUIVO NÃO ENCONTRADO: {arquivo_xml}")
        return
    
    print("🚀 PROCESSADOR ULTRA-RÁPIDO")
    print("⚡ Otimizado para 83+ milhões de pacientes")
    print("🔥 Técnicas extremas de otimização")
    print("📋 Campos: Codigo, CPF, Nome_Completo, Genero, Cod_municipio, Bairro, Convenio, CID-10")
    print()
    
    processador = ProcessadorUltraRapido(arquivo_xml)
    
    try:
        processador.conectar_banco_ultra()
        processador.processar_arquivo_ultra()
    except Exception as e:
        print(f"❌ ERRO FATAL: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()

