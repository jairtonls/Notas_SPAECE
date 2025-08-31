"""
Diálogo para mapear colunas do Excel importado
"""

import tkinter as tk
from tkinter import ttk, messagebox
from ..config import Styles


class ColumnMappingDialog:
    """Diálogo para mapear colunas do Excel importado"""
    
    def __init__(self, parent, excel_columns):
        self.result = None
        self.excel_columns = [''] + excel_columns  # Adicionar opção vazia
        
        # Criar janela modal
        self.dialog = tk.Toplevel(parent)
        self.dialog.title("Mapeamento de Colunas - Importação Excel")
        self.dialog.geometry("500x600")
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        # Centralizar janela
        self.dialog.geometry("+%d+%d" % (parent.winfo_rootx() + 100, parent.winfo_rooty() + 100))
        
        self.create_widgets()
        
        # Aguardar fechamento
        self.dialog.wait_window()

    def create_widgets(self):
        """Criar widgets do diálogo"""
        main_frame = ttk.Frame(self.dialog, padding=20)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Título e instruções
        title_label = ttk.Label(main_frame, text="Mapeamento de Colunas", 
                               font=('Segoe UI', 14, 'bold'))
        title_label.pack(pady=(0, 10))
        
        instruction_text = ("Selecione as colunas do arquivo Excel que correspondem "
                           "aos campos do sistema:")
        ttk.Label(main_frame, text=instruction_text, 
                 wraplength=450, font=Styles.NORMAL_FONT).pack(pady=(0, 20))
        
        # Frame para mapeamentos
        mapping_frame = ttk.Frame(main_frame)
        mapping_frame.pack(fill=tk.BOTH, expand=True)
        
        # Mapeamento Nome (obrigatório)
        nome_frame = ttk.LabelFrame(mapping_frame, text="Nome do Aluno (OBRIGATÓRIO)", padding=10)
        nome_frame.pack(fill=tk.X, pady=5)
        
        self.nome_var = tk.StringVar()
        self.nome_combo = ttk.Combobox(nome_frame, textvariable=self.nome_var,
                                      values=self.excel_columns, state="readonly", width=50)
        self.nome_combo.pack(fill=tk.X)
        
        # Auto-selecionar se encontrar coluna provável
        probable_nome = self.find_probable_column(['nome', 'name', 'aluno', 'student', 'estudante'])
        if probable_nome:
            self.nome_combo.set(probable_nome)
        
        # Mapeamento Porcentagem (obrigatório)
        pct_frame = ttk.LabelFrame(mapping_frame, text="Porcentagem/Nota (OBRIGATÓRIO)", padding=10)
        pct_frame.pack(fill=tk.X, pady=5)
        
        self.pct_var = tk.StringVar()
        self.pct_combo = ttk.Combobox(pct_frame, textvariable=self.pct_var,
                                     values=self.excel_columns, state="readonly", width=50)
        self.pct_combo.pack(fill=tk.X)
        
        # Auto-selecionar se encontrar coluna provável
        probable_pct = self.find_probable_column(['porcentagem', 'nota', 'grade', 'score', '%', 'percent'])
        if probable_pct:
            self.pct_combo.set(probable_pct)
        
        # Mapeamento Data (opcional)
        data_frame = ttk.LabelFrame(mapping_frame, text="Data da Prova (OPCIONAL)", padding=10)
        data_frame.pack(fill=tk.X, pady=5)
        
        self.data_var = tk.StringVar()
        self.data_combo = ttk.Combobox(data_frame, textvariable=self.data_var,
                                      values=self.excel_columns, state="readonly", width=50)
        self.data_combo.pack(fill=tk.X, pady=(0, 5))
        
        ttk.Label(data_frame, text="Se não selecionado, será usada a data atual", 
                 foreground='gray', font=Styles.SMALL_FONT).pack(anchor=tk.W)
        
        # Auto-selecionar se encontrar coluna provável
        probable_data = self.find_probable_column(['data', 'date', 'data_prova', 'quando'])
        if probable_data:
            self.data_combo.set(probable_data)
        
        # Preview dos dados
        preview_frame = ttk.LabelFrame(mapping_frame, text="Colunas Disponíveis no Excel", padding=10)
        preview_frame.pack(fill=tk.BOTH, expand=True, pady=(10, 0))
        
        # Lista das colunas encontradas
        columns_text = tk.Text(preview_frame, height=6, wrap=tk.WORD, 
                              font=Styles.NORMAL_FONT, bg='#f8f9fa')
        columns_text.pack(fill=tk.BOTH, expand=True)
        
        columns_list = "\n".join([f"• {col}" for col in self.excel_columns[1:]])  # Pular primeira opção vazia
        columns_text.insert(tk.END, columns_list)
        columns_text.configure(state=tk.DISABLED)
        
        # Botões
        buttons_frame = ttk.Frame(main_frame)
        buttons_frame.pack(fill=tk.X, pady=(20, 0))
        
        ttk.Button(buttons_frame, text="Cancelar", command=self.cancel).pack(side=tk.RIGHT, padx=(5, 0))
        ttk.Button(buttons_frame, text="Importar", command=self.import_data).pack(side=tk.RIGHT)

    def find_probable_column(self, keywords):
        """Encontrar coluna provável baseada em palavras-chave"""
        for col in self.excel_columns[1:]:  # Pular opção vazia
            col_lower = col.lower()
            for keyword in keywords:
                if keyword in col_lower:
                    return col
        return None

    def import_data(self):
        """Validar e confirmar importação"""
        nome_col = self.nome_var.get()
        pct_col = self.pct_var.get()
        data_col = self.data_var.get() if self.data_var.get() else None
        
        # Validações
        if not nome_col:
            messagebox.showerror("Erro", "É obrigatório selecionar a coluna do Nome!")
            return
        
        if not pct_col:
            messagebox.showerror("Erro", "É obrigatório selecionar a coluna da Porcentagem/Nota!")
            return
        
        if nome_col == pct_col:
            messagebox.showerror("Erro", "As colunas de Nome e Porcentagem não podem ser iguais!")
            return
        
        # Resultado do mapeamento
        self.result = {
            'nome': nome_col,
            'porcentagem': pct_col,
            'data': data_col
        }
        
        self.dialog.destroy()

    def cancel(self):
        """Cancelar diálogo"""
        self.dialog.destroy()