"""
Diálogo para adicionar/editar notas dos alunos
"""

import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime, date
from ..ui.autocomplete_combobox import AutoCompleteCombobox
from ..config import Styles


class GradeDialog:
    """Diálogo para adicionar ou editar notas"""
    
    def __init__(self, parent, title, initial_values=None, existing_students=None):
        self.result = None
        self.existing_students = existing_students or []
        
        # Criar janela modal
        self.dialog = tk.Toplevel(parent)
        self.dialog.title(title)
        self.dialog.geometry("400x350")
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        # Centralizar janela
        self.dialog.geometry("+%d+%d" % (parent.winfo_rootx() + 50, parent.winfo_rooty() + 50))
        
        self.create_widgets(initial_values)
        
        # Aguardar fechamento
        self.dialog.wait_window()

    def create_widgets(self, initial_values):
        """Criar widgets do diálogo"""
        main_frame = ttk.Frame(self.dialog, padding=20)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Nome do aluno com autocompletar
        ttk.Label(main_frame, text="Nome do Aluno:", font=Styles.LABEL_FONT).pack(anchor=tk.W, pady=(0, 5))
        
        self.nome_var = tk.StringVar(value=initial_values[0] if initial_values else "")
        
        # Usar Combobox com autocompletar
        self.nome_entry = AutoCompleteCombobox(
            main_frame, 
            textvariable=self.nome_var, 
            suggestions=self.existing_students,
            font=Styles.SUBTITLE_FONT,
            width=37
        )
        self.nome_entry.pack(fill=tk.X, pady=(0, 15))
        
        # Porcentagem
        ttk.Label(main_frame, text="Porcentagem (0-100):", font=Styles.LABEL_FONT).pack(anchor=tk.W, pady=(0, 5))
        self.porcentagem_var = tk.StringVar(value=str(initial_values[1]) if initial_values else "")
        porcentagem_entry = ttk.Entry(main_frame, textvariable=self.porcentagem_var, width=40, font=Styles.SUBTITLE_FONT)
        porcentagem_entry.pack(fill=tk.X, pady=(0, 15))
        
        # Data da prova
        ttk.Label(main_frame, text="Data da Prova (opcional):", font=Styles.LABEL_FONT).pack(anchor=tk.W, pady=(0, 5))
        self.data_var = tk.StringVar()
        if initial_values and len(initial_values) > 2 and initial_values[2]:
            if hasattr(initial_values[2], 'strftime'):
                self.data_var.set(initial_values[2].strftime('%d/%m/%Y'))
            else:
                self.data_var.set(str(initial_values[2]))
        else:
            self.data_var.set(datetime.now().strftime('%d/%m/%Y'))
        
        data_entry = ttk.Entry(main_frame, textvariable=self.data_var, width=40, font=Styles.SUBTITLE_FONT)
        data_entry.pack(fill=tk.X, pady=(0, 5))
        
        ttk.Label(main_frame, text="Formato: DD/MM/AAAA", 
                 foreground='gray', font=Styles.SMALL_FONT).pack(anchor=tk.W, pady=(0, 15))
        
        # Dica para autocompletar
        hint_frame = ttk.Frame(main_frame)
        hint_frame.pack(fill=tk.X, pady=(0, 15))
        
        hint_label = ttk.Label(hint_frame, text="Dica: Digite 2+ letras para sugestões | Clique na seta para ver todos os alunos", 
                              foreground='#6b7280', font=Styles.SMALL_FONT)
        hint_label.pack(anchor=tk.W)
        
        # Botões
        buttons_frame = ttk.Frame(main_frame)
        buttons_frame.pack(fill=tk.X, pady=(20, 0))
        
        ttk.Button(buttons_frame, text="Cancelar", command=self.cancel).pack(side=tk.RIGHT, padx=(5, 0))
        ttk.Button(buttons_frame, text="Salvar", command=self.save).pack(side=tk.RIGHT)
        
        # Focar no campo de nome
        self.nome_entry.focus_set()
        
        # Bind Enter no campo de porcentagem para facilitar
        porcentagem_entry.bind('<Return>', lambda e: self.save())

    def save(self):
        """Salvar dados do formulário"""
        nome = self.nome_var.get().strip()
        porcentagem_str = self.porcentagem_var.get().strip()
        data_str = self.data_var.get().strip()
        
        # Validações
        if not nome:
            messagebox.showerror("Erro", "Nome do aluno é obrigatório!")
            return
        
        try:
            porcentagem = float(porcentagem_str)
            if porcentagem < 0 or porcentagem > 100:
                messagebox.showerror("Erro", "Porcentagem deve estar entre 0 e 100!")
                return
        except ValueError:
            messagebox.showerror("Erro", "Porcentagem deve ser um número!")
            return
        
        # Processar data
        if data_str:
            try:
                data_prova = datetime.strptime(data_str, '%d/%m/%Y').date()
            except ValueError:
                messagebox.showerror("Erro", "Data inválida! Use o formato DD/MM/AAAA")
                return
        else:
            data_prova = date.today()
        
        self.result = (nome, porcentagem, data_prova)
        self.dialog.destroy()

    def cancel(self):
        """Cancelar diálogo"""
        self.dialog.destroy()