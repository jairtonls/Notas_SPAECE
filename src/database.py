"""
Gerenciador de banco de dados SQLite para o sistema de acompanhamento
"""

import sqlite3
import os
import sys
from tkinter import messagebox


class DatabaseManager:
    """Gerenciador do banco de dados SQLite"""
    
    def __init__(self):
        # CORREÇÃO: Garantir que o banco seja salvo no diretório correto
        self.db_path = self._get_database_path()
        self.conn = None
        self.init_database()
    
    def _get_database_path(self):
        """Obter caminho correto para o banco de dados"""
        if getattr(sys, 'frozen', False):
            # Se estamos executando como .exe compilado
            # Usar o diretório onde o .exe está localizado
            application_path = os.path.dirname(sys.executable)
        else:
            # Se estamos executando o script Python normal
            application_path = os.path.dirname(os.path.abspath(__file__))
            application_path = os.path.dirname(application_path)  # Subir um nível da pasta src
        
        db_path = os.path.join(application_path, "dados_alunos.db")
        print(f"Caminho do banco de dados: {db_path}")  # Debug
        return db_path
    
    def init_database(self):
        """Inicializar banco de dados SQLite"""
        try:
            # Certificar que o diretório existe
            db_dir = os.path.dirname(self.db_path)
            if not os.path.exists(db_dir):
                os.makedirs(db_dir)
            
            self.conn = sqlite3.connect(self.db_path)
            self.conn.execute('PRAGMA foreign_keys = ON')
            
            # Criar tabela de notas
            self.conn.execute('''
                CREATE TABLE IF NOT EXISTS notas (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nome TEXT NOT NULL,
                    porcentagem REAL NOT NULL CHECK (porcentagem >= 0 AND porcentagem <= 100),
                    data_prova DATE NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Criar índices para melhor performance
            self.conn.execute('CREATE INDEX IF NOT EXISTS idx_nome ON notas(nome)')
            self.conn.execute('CREATE INDEX IF NOT EXISTS idx_data_prova ON notas(data_prova)')
            
            self.conn.commit()
            print(f"Banco de dados inicializado em: {self.db_path}")  # Debug
            
        except sqlite3.Error as e:
            messagebox.showerror("Erro de Banco", f"Erro ao inicializar banco de dados: {str(e)}")
    
    def get_connection(self):
        """Retornar conexão com o banco"""
        return self.conn
    
    def close(self):
        """Fechar conexão com banco"""
        if self.conn:
            self.conn.close()