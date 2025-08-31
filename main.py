#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Sistema de Acompanhamento de Alunos
Arquivo principal da aplicação
"""

import tkinter as tk
from src.app import StudentTrackerApp


def main():
    """Função principal da aplicação"""
    root = tk.Tk()
    
    # Configurar ícone da aplicação (opcional)
    try:
        root.iconbitmap('icon.ico')
    except:
        pass
    
    # Inicializar aplicação
    app = StudentTrackerApp(root)
    
    # Iniciar loop principal
    root.mainloop()


if __name__ == "__main__":
    main()