"""
Interface principal da aplicação
"""

import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
from ..config import Colors, Styles, Config


class MainWindow:
    """Classe responsável pela interface principal"""
    
    def __init__(self, root, app):
        self.root = root
        self.app = app
        self.setup_styles()
        self.create_widgets()
        
    def setup_styles(self):
        """Configurar estilos customizados"""
        self.style = ttk.Style()
        self.style.theme_use('clam')
        
        # Configurar estilos dos widgets
        self.style.configure('Title.TLabel', 
                           font=Styles.TITLE_FONT,
                           foreground=Colors.TEXT_PRIMARY,
                           background=Colors.CARD_BACKGROUND)
        
        self.style.configure('Subtitle.TLabel',
                           font=Styles.SUBTITLE_FONT,
                           foreground=Colors.TEXT_PRIMARY,
                           background=Colors.CARD_BACKGROUND)
        
        self.style.configure('Card.TFrame',
                           background=Colors.CARD_BACKGROUND,
                           relief='solid',
                           borderwidth=1)
    
    def create_widgets(self):
        """Criar todos os widgets da interface"""
        # Header
        self.create_header()
        
        # Área principal
        main_frame = ttk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=(0, 20))
        
        # Painel esquerdo - Controles
        self.create_control_panel(main_frame)
        
        # Painel direito - Tabela e detalhes
        self.create_data_panel(main_frame)
        
        # Status bar
        self.create_status_bar()
    
    def create_header(self):
        """Criar cabeçalho da aplicação"""
        header_frame = ttk.Frame(self.root, style='Card.TFrame')
        header_frame.pack(fill=tk.X, padx=20, pady=20)
        
        # Título e descrição
        title_frame = ttk.Frame(header_frame)
        title_frame.pack(side=tk.LEFT, padx=20, pady=15)
        
        ttk.Label(title_frame, text=Config.WINDOW_TITLE, 
                 style='Title.TLabel').pack(anchor=tk.W)
        ttk.Label(title_frame, text="Gerencie e monitore o desempenho acadêmico dos seus alunos - Banco SQL", 
                 style='Subtitle.TLabel').pack(anchor=tk.W, pady=(5, 0))
        
        # Botões principais
        buttons_frame = ttk.Frame(header_frame)
        buttons_frame.pack(side=tk.RIGHT, padx=20, pady=15)
        
        ttk.Button(buttons_frame, text="Nova Nota", 
                  command=self.app.add_grade, width=13).pack(side=tk.LEFT, padx=2)
        ttk.Button(buttons_frame, text="Importar Excel", 
                  command=self.app.import_excel, width=13).pack(side=tk.LEFT, padx=2)
        ttk.Button(buttons_frame, text="Relatório", 
                  command=self.app.generate_report, width=13).pack(side=tk.LEFT, padx=2)
        ttk.Button(buttons_frame, text="Backup", 
                  command=self.app.backup_database, width=13).pack(side=tk.LEFT, padx=2)
    
    def create_control_panel(self, parent):
        """Criar painel de controles à esquerda"""
        control_frame = ttk.Frame(parent, style='Card.TFrame', width=Config.CONTROL_PANEL_WIDTH)
        control_frame.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))
        control_frame.pack_propagate(False)
        
        # Título do painel
        ttk.Label(control_frame, text="Controles", 
                 font=('Segoe UI', 12, 'bold')).pack(pady=(15, 10))
        
        # Pesquisa
        search_frame = ttk.LabelFrame(control_frame, text="Pesquisar Aluno", padding=10)
        search_frame.pack(fill=tk.X, padx=15, pady=5)
        
        self.search_var = tk.StringVar()
        self.search_var.trace('w', self.app.filter_students)
        search_entry = ttk.Entry(search_frame, textvariable=self.search_var, width=30)
        search_entry.pack(fill=tk.X)
        
        # Botão para limpar filtros
        clear_button = ttk.Button(search_frame, text="Limpar Filtros", 
                                command=self.app.clear_filters, width=27)
        clear_button.pack(fill=tk.X, pady=(10, 0))
        
        # Filtros
        filter_frame = ttk.LabelFrame(control_frame, text="Filtros", padding=10)
        filter_frame.pack(fill=tk.X, padx=15, pady=10)
        
        # Filtro por tendência
        ttk.Label(filter_frame, text="Tendência:").pack(anchor=tk.W)
        self.trend_filter = ttk.Combobox(filter_frame, values=["Todos", "Evoluindo", "Estável", "Em queda"],
                                        state="readonly", width=27)
        self.trend_filter.set("Todos")
        self.trend_filter.pack(fill=tk.X, pady=5)
        self.trend_filter.bind('<<ComboboxSelected>>', self.app.filter_students)
        
        # Estatísticas
        stats_frame = ttk.LabelFrame(control_frame, text="Estatísticas Gerais", padding=10)
        stats_frame.pack(fill=tk.X, padx=15, pady=10)
        
        self.stats_labels = {}
        stats_info = [
            ("Total de Alunos:", "total_students"),
            ("Total de Notas:", "total_grades"),
            ("Média Geral:", "overall_average"),
            ("Melhor Nota:", "best_grade")
        ]
        
        for text, key in stats_info:
            frame = ttk.Frame(stats_frame)
            frame.pack(fill=tk.X, pady=2)
            ttk.Label(frame, text=text).pack(side=tk.LEFT)
            self.stats_labels[key] = ttk.Label(frame, text="0", foreground=Colors.PRIMARY)
            self.stats_labels[key].pack(side=tk.RIGHT)
        
        # Alertas
        self.alerts_frame = ttk.LabelFrame(control_frame, text="Alertas", padding=10)
        self.alerts_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=10)
        
        self.alerts_text = tk.Text(self.alerts_frame, height=Config.ALERTS_TEXT_HEIGHT, wrap=tk.WORD, 
                                  font=Styles.NORMAL_FONT, bg=Colors.CARD_BACKGROUND, fg=Colors.TEXT_SECONDARY)
        self.alerts_text.pack(fill=tk.BOTH, expand=True)

    def create_data_panel(self, parent):
        """Criar painel de dados à direita"""
        data_frame = ttk.Frame(parent)
        data_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        # Notebook para abas
        self.notebook = ttk.Notebook(data_frame)
        self.notebook.pack(fill=tk.BOTH, expand=True)
        
        # Aba 1: Lista de Alunos
        self.create_students_tab()
        
        # Aba 2: Histórico Detalhado
        self.create_history_tab()

    def create_students_tab(self):
        """Criar aba de lista de alunos"""
        students_frame = ttk.Frame(self.notebook)
        self.notebook.add(students_frame, text="Lista de Alunos")
        
        # Treeview para mostrar alunos agrupados
        columns = ("Nome", "Última Nota", "Média", "Total Provas", "Tendência", "Última Data")
        self.students_tree = ttk.Treeview(students_frame, columns=columns, show="headings", height=Config.TREEVIEW_HEIGHT)
        
        # Configurar colunas
        for col in columns:
            self.students_tree.heading(col, text=col)
            self.students_tree.column(col, width=Config.COLUMN_WIDTHS.get(col, 100))
        
        # Scrollbars
        v_scroll = ttk.Scrollbar(students_frame, orient=tk.VERTICAL, command=self.students_tree.yview)
        h_scroll = ttk.Scrollbar(students_frame, orient=tk.HORIZONTAL, command=self.students_tree.xview)
        self.students_tree.configure(yscrollcommand=v_scroll.set, xscrollcommand=h_scroll.set)
        
        # Pack treeview e scrollbars
        self.students_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        v_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        h_scroll.pack(side=tk.BOTTOM, fill=tk.X)
        
        # Botões de ação
        buttons_frame = ttk.Frame(students_frame)
        buttons_frame.pack(fill=tk.X, pady=10)
        
        ttk.Button(buttons_frame, text="Editar Selecionado", 
                  command=self.app.edit_selected).pack(side=tk.LEFT, padx=5)
        ttk.Button(buttons_frame, text="Ver Histórico Completo", 
                  command=self.app.view_student_history).pack(side=tk.LEFT, padx=5)
        
        # Bind eventos
        self.students_tree.bind('<Double-1>', lambda e: self.app.view_student_history())

    def create_history_tab(self):
        """Criar aba de histórico detalhado"""
        history_frame = ttk.Frame(self.notebook)
        self.notebook.add(history_frame, text="Histórico Completo")
        
        # Treeview para mostrar todas as notas
        columns = ("ID", "Nome", "Porcentagem", "Data da Prova", "Tendência")
        self.history_tree = ttk.Treeview(history_frame, columns=columns, show="headings", height=Config.HISTORY_TREEVIEW_HEIGHT)
        
        # Configurar colunas
        for col in columns:
            self.history_tree.heading(col, text=col)
            self.history_tree.column(col, width=Config.COLUMN_WIDTHS.get(col, 100))
        
        # Scrollbars para histórico
        v_scroll2 = ttk.Scrollbar(history_frame, orient=tk.VERTICAL, command=self.history_tree.yview)
        h_scroll2 = ttk.Scrollbar(history_frame, orient=tk.HORIZONTAL, command=self.history_tree.xview)
        self.history_tree.configure(yscrollcommand=v_scroll2.set, xscrollcommand=h_scroll2.set)
        
        # Pack
        self.history_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        v_scroll2.pack(side=tk.RIGHT, fill=tk.Y)
        h_scroll2.pack(side=tk.BOTTOM, fill=tk.X)
        
        # Botões de ação
        buttons_frame = ttk.Frame(history_frame)
        buttons_frame.pack(fill=tk.X, pady=10)
        
        ttk.Button(buttons_frame, text="Excluir Selecionado", 
            command=self.app.delete_selected).pack(side=tk.LEFT, padx=5)
        
        # Bind eventos
        self.history_tree.bind('<Double-1>', lambda e: self.app.edit_selected())

    def create_status_bar(self):
        """Criar barra de status"""
        self.status_bar = ttk.Label(self.root, text="Conectado ao banco SQL - Pronto", 
                                   relief=tk.SUNKEN, anchor=tk.W,
                                   background=Colors.STATUS_BG, foreground=Colors.STATUS_FG)
        self.status_bar.pack(side=tk.BOTTOM, fill=tk.X)

    def update_students_tree(self, app):
        """Atualizar árvore de estudantes"""
        # Limpar árvore
        for item in self.students_tree.get_children():
            self.students_tree.delete(item)
        
        search_term = self.search_var.get().lower()
        trend_filter = self.trend_filter.get()
        
        try:
            # Query para obter dados dos alunos
            query = """
            WITH student_stats AS (
                SELECT nome,
                       COUNT(*) as total_notas,
                       COUNT(CASE WHEN porcentagem > 0 THEN 1 END) as notas_validas,
                       AVG(CASE WHEN porcentagem > 0 THEN porcentagem END) as media,
                       MAX(data_prova) as ultima_data,
                       (SELECT porcentagem FROM notas n2 
                        WHERE n2.nome = notas.nome 
                        ORDER BY data_prova DESC, id DESC LIMIT 1) as ultima_nota
                FROM notas
                GROUP BY nome
            )
            SELECT nome, ultima_nota, media, notas_validas, ultima_data
            FROM student_stats
            WHERE notas_validas > 0
            ORDER BY nome
            """
            
            cursor = app.conn.execute(query)
            students = cursor.fetchall()
            
            for nome, ultima_nota, media, total_provas, ultima_data in students:
                # Aplicar filtro de pesquisa
                if search_term and search_term not in nome.lower():
                    continue
                
                # Calcular tendência
                trend = app.calculate_student_trend(nome)
                
                # Aplicar filtro de tendência
                if trend_filter != "Todos" and trend != trend_filter:
                    continue
                
                # Formatar exibição
                ultima_nota_display = f"{ultima_nota}%" if ultima_nota > 0 else "Ausente"
                media_display = f"{media:.1f}%" if media else "N/A"
                data_display = ultima_data if ultima_data else "N/A"
                
                # Inserir na árvore
                self.students_tree.insert('', tk.END, values=(
                    nome, ultima_nota_display, media_display, 
                    total_provas, trend, data_display
                ))
                
        except sqlite3.Error as e:
            messagebox.showerror("Erro", f"Erro ao carregar lista de alunos: {str(e)}")

    def update_history_tree(self, app):
        """Atualizar árvore de histórico"""
        # Limpar árvore
        for item in self.history_tree.get_children():
            self.history_tree.delete(item)
        
        search_term = self.search_var.get().lower()
        
        try:
            # Query para histórico completo
            query = """
            SELECT id, nome, porcentagem, data_prova
            FROM notas
            ORDER BY data_prova DESC, nome ASC
            """
            
            cursor = app.conn.execute(query)
            history = cursor.fetchall()
            
            for record_id, nome, porcentagem, data_prova in history:
                # Aplicar filtro de pesquisa
                if search_term and search_term not in nome.lower():
                    continue
                
                # Calcular tendência para este registro
                trend = app.calculate_record_trend(nome, data_prova, porcentagem)
                
                # Formatar exibições
                grade_display = f"{porcentagem}%" if porcentagem > 0 else "Ausente (0%)"
                date_display = data_prova if data_prova else "N/A"
                
                # Inserir na árvore
                self.history_tree.insert('', tk.END, values=(
                    record_id, nome, grade_display, date_display, trend
                ))
                
        except sqlite3.Error as e:
            messagebox.showerror("Erro", f"Erro ao carregar histórico: {str(e)}")

    def update_statistics(self, app):
        """Atualizar estatísticas gerais"""
        try:
            # Contar alunos únicos
            cursor = app.conn.execute("SELECT COUNT(DISTINCT nome) FROM notas")
            total_students = cursor.fetchone()[0]
            
            # Contar notas válidas
            cursor = app.conn.execute("SELECT COUNT(*) FROM notas WHERE porcentagem > 0")
            total_grades = cursor.fetchone()[0]
            
            # Calcular média geral (apenas notas válidas)
            cursor = app.conn.execute("SELECT AVG(porcentagem) FROM notas WHERE porcentagem > 0")
            overall_avg = cursor.fetchone()[0] or 0
            
            # Melhor nota
            cursor = app.conn.execute("SELECT MAX(porcentagem) FROM notas WHERE porcentagem > 0")
            best_grade = cursor.fetchone()[0] or 0
            
            # Atualizar labels
            self.stats_labels['total_students'].config(text=str(total_students))
            self.stats_labels['total_grades'].config(text=str(total_grades))
            self.stats_labels['overall_average'].config(
                text=f"{overall_avg:.1f}%" if overall_avg > 0 else "N/A"
            )
            self.stats_labels['best_grade'].config(
                text=f"{best_grade}%" if best_grade > 0 else "N/A"
            )
            
        except sqlite3.Error as e:
            messagebox.showerror("Erro", f"Erro ao calcular estatísticas: {str(e)}")