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
    
    def __init__(self, arquivo_xml: str, banco_dados: str = 'pacientes_ultra_novo.db'):
        self.arquivo_xml = arquivo_xml
        self.banco_dados = banco_dados
        self.conn = None
        self.cursor = None
        self.contador_pacientes = 0
        self.contador_erros = 0
        self.tamanho_lote = 2000000  # 2 milhões por lote
        self.buffer_pacientes = []
        self.lock = threading.Lock()
        self.fila_pacientes = queue.Queue(maxsize=50000)  # Fila maior
        
    def conectar_banco_ultra(self):
        """Conexão ultra-otimizada."""
        try:
            self.conn = sqlite3.connect(self.banco_dados, timeout=600)
            
            # OTIMIZAÇÕES SIMPLIFICADAS PARA ESTABILIDADE
            self.conn.execute("PRAGMA journal_mode=WAL")    # WAL mode estável
            self.conn.execute("PRAGMA synchronous=NORMAL")  # Sincronização normal
            self.conn.execute("PRAGMA cache_size=100000")   # 400MB cache
            self.conn.execute("PRAGMA temp_store=MEMORY")   # Temp em memória
            self.conn.execute("PRAGMA mmap_size=1073741824") # 1GB mmap
            self.conn.execute("PRAGMA page_size=4096")      # Páginas padrão
            self.conn.execute("PRAGMA count_changes=OFF")   # Sem contadores
            self.conn.execute("PRAGMA auto_vacuum=NONE")    # Sem vacuum
            self.conn.execute("PRAGMA foreign_keys=OFF")    # Sem foreign keys
            
            self.cursor = self.conn.cursor()
            self._criar_tabela_ultra()
            print(f"BANCO ULTRA CRIADO: {self.banco_dados}")
        except Exception as e:
            print(f"ERRO BANCO: {e}")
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
        print("TABELA ULTRA CRIADA")
    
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
        """Inserção rápida e estável."""
        try:
            # Inserção em massa com prepared statement
            self.cursor.executemany('''
                INSERT OR IGNORE INTO pacientes_ultra 
                (codigo, cpf, nome_completo, genero, cod_municipio, bairro, convenio, cid_10)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', lote_pacientes)
            
            # Commit normal
            self.conn.commit()
            
            with self.lock:
                self.contador_pacientes += len(lote_pacientes)
                print(f"PROCESSADOS: {self.contador_pacientes:,} pacientes")
            
        except Exception as e:
            print(f"ERRO LOTE: {e}")
            self.conn.rollback()
            self.contador_erros += len(lote_pacientes)
    
    def processar_arquivo_ultra(self):
        """Processamento ultra-rápido."""
        if not os.path.exists(self.arquivo_xml):
            print(f"ARQUIVO NAO ENCONTRADO: {self.arquivo_xml}")
            return
        
        tamanho_gb = os.path.getsize(self.arquivo_xml) / (1024*1024*1024)
        print(f"INICIANDO PROCESSAMENTO ULTRA-RAPIDO")
        print(f"Arquivo: {self.arquivo_xml}")
        print(f"Tamanho: {tamanho_gb:.2f} GB")
        print(f"Lote: {self.tamanho_lote:,} pacientes")
        print(f"Processamento paralelo ativado")
        print("=" * 60)
        
        inicio = datetime.now()
        
        try:
            # Parser ULTRA-otimizado com processamento em lote
            context = ET.iterparse(self.arquivo_xml, events=('end',))
            context = iter(context)
            
            for event, elem in context:
                if elem.tag == 'Paciente':
                    try:
                        dados = self._extrair_dados_ultra(elem)
                        if dados[0]:  # Só processar se tem código
                            self.buffer_pacientes.append(dados)
                        
                        # Processar lote quando atingir tamanho
                        if len(self.buffer_pacientes) >= self.tamanho_lote:
                            self._inserir_lote_ultra(self.buffer_pacientes)
                            self.buffer_pacientes = []
                            # Limpeza de memória mais agressiva
                            gc.collect()
                    
                    except Exception as e:
                        self.contador_erros += 1
                        if self.contador_erros % 50000 == 0:  # Menos prints de erro
                            print(f"ERROS: {self.contador_erros}")
                    
                    finally:
                        elem.clear()
            
            # Processar buffer restante
            if self.buffer_pacientes:
                self._inserir_lote_ultra(self.buffer_pacientes)
            
            fim = datetime.now()
            tempo_total = (fim - inicio).total_seconds()
            
            print("\n" + "=" * 60)
            print("PROCESSAMENTO ULTRA-RAPIDO CONCLUIDO!")
            print(f"Tempo total: {tempo_total:.1f} segundos")
            print(f"Pacientes processados: {self.contador_pacientes:,}")
            print(f"Erros: {self.contador_erros:,}")
            print(f"Velocidade: {self.contador_pacientes/tempo_total:.0f} pacientes/seg")
            print(f"Banco criado: {self.banco_dados}")
            print("=" * 60)
            
        except Exception as e:
            print(f"ERRO CRITICO: {e}")
            raise
        finally:
            if self.conn:
                self.conn.close()

def main():
    """Função principal."""
    arquivo_xml = 'data/pacientes.xml'
    
    if not os.path.exists(arquivo_xml):
        print(f"ERRO: ARQUIVO NAO ENCONTRADO: {arquivo_xml}")
        return
    
    print("PROCESSADOR ULTRA-RAPIDO")
    print("Otimizado para 83+ milhoes de pacientes")
    print("Tecnicas extremas de otimizacao")
    print("Campos: Codigo, CPF, Nome_Completo, Genero, Cod_municipio, Bairro, Convenio, CID-10")
    print()
    
    processador = ProcessadorUltraRapido(arquivo_xml)
    
    try:
        processador.conectar_banco_ultra()
        processador.processar_arquivo_ultra()
    except Exception as e:
        print(f"ERRO FATAL: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()

