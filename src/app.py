"""
Classe principal da aplicação de acompanhamento de alunos
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import sqlite3
import pandas as pd
import os
from datetime import datetime, date
from tkinter import font

from .database import DatabaseManager
from .ui.main_window import MainWindow
from .dialogs.grade_dialog import GradeDialog
from .dialogs.column_mapping_dialog import ColumnMappingDialog
from .dialogs.report_window import ReportWindow
from .config import Colors, Styles


class StudentTrackerApp:
    """Classe principal da aplicação"""
    
    def __init__(self, root):
        self.root = root
        self.root.title("Sistema de Acompanhamento de Alunos")
        
        # Debug: Mostrar diretório atual
        import sys
        print(f"Diretório atual: {os.getcwd()}")
        print(f"Executável: {sys.executable}")
        print(f"Frozen (exe): {getattr(sys, 'frozen', False)}")
        
        # Configurar janela
        self._setup_window()
        
        # Inicializar database
        self.db_manager = DatabaseManager()
        self.conn = self.db_manager.get_connection()
        
        # Mostrar onde o banco foi criado
        print(f"Banco de dados em: {self.db_manager.db_path}")
        
        # Configurar UI
        self.ui = MainWindow(self.root, self)
        
        # Configurar eventos
        self._setup_bindings()
        
        # Carregar dados
        self.refresh_displays()

    def _setup_window(self):
        """Configurar janela principal"""
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        self.root.geometry(f"{screen_width}x{screen_height}+0+0")
        self.root.configure(bg=Colors.DARK_BACKGROUND)
        self.root.bind('<Escape>', lambda event: self.root.attributes('-fullscreen', False))

    def _setup_bindings(self):
        """Configurar eventos e bindings"""
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)

    # Métodos de dados
    def get_student_names(self):
        """Obter lista de nomes únicos dos alunos do banco"""
        try:
            cursor = self.conn.execute("SELECT DISTINCT nome FROM notas ORDER BY nome")
            return [row[0] for row in cursor.fetchall()]
        except sqlite3.Error as e:
            messagebox.showerror("Erro", f"Erro ao obter nomes dos alunos: {str(e)}")
            return []

    def check_regression(self, nome, nova_nota):
        """Verificar se houve regressão no desempenho"""
        if nova_nota == 0:
            return
            
        try:
            cursor = self.conn.execute(
                "SELECT porcentagem FROM notas WHERE nome = ? AND porcentagem > 0 "
                "ORDER BY data_prova DESC, id DESC LIMIT 1",
                (nome,)
            )
            result = cursor.fetchone()
            
            if result:
                last_grade = result[0]
                if nova_nota < last_grade:
                    alert = f"ATENÇÃO: {nome} teve queda no rendimento!\n"
                    alert += f"Nota anterior: {last_grade}% → Nova nota: {nova_nota}%\n"
                    alert += f"Diferença: -{last_grade - nova_nota:.1f}%\n\n"
                    
                    current_text = self.ui.alerts_text.get(1.0, tk.END)
                    self.ui.alerts_text.delete(1.0, tk.END)
                    self.ui.alerts_text.insert(1.0, alert + current_text)
                    
        except sqlite3.Error as e:
            print(f"Erro ao verificar regressão: {e}")

    def calculate_student_trend(self, nome):
        """Calcular tendência de um aluno específico"""
        try:
            cursor = self.conn.execute(
                """SELECT porcentagem FROM notas 
                   WHERE nome = ? AND porcentagem > 0 
                   ORDER BY data_prova DESC, id DESC LIMIT 2""",
                (nome,)
            )
            grades = cursor.fetchall()
            
            if len(grades) >= 2:
                current_grade = grades[0][0]
                prev_grade = grades[1][0]
                
                if current_grade > prev_grade:
                    return "Evoluindo"
                elif current_grade < prev_grade:
                    return "Em queda"
                else:
                    return "Estável"
            else:
                return "Sem dados"
                
        except sqlite3.Error:
            return "Erro"

    def calculate_record_trend(self, nome, data_prova, porcentagem):
        """Calcular tendência para um registro específico"""
        if porcentagem == 0:
            return "Ausente"
        
        try:
            cursor = self.conn.execute(
                """SELECT porcentagem FROM notas 
                   WHERE nome = ? AND porcentagem > 0 AND data_prova < ?
                   ORDER BY data_prova DESC, id DESC LIMIT 1""",
                (nome, data_prova)
            )
            result = cursor.fetchone()
            
            if result:
                prev_grade = result[0]
                if porcentagem > prev_grade:
                    return "Evoluindo"
                elif porcentagem < prev_grade:
                    return "Em queda"
                else:
                    return "Estável"
            else:
                return "Primeira nota"
                
        except sqlite3.Error:
            return "Erro"

    # Métodos de interface
    def add_grade(self):
        """Adicionar nova nota"""
        student_names = self.get_student_names()
        dialog = GradeDialog(self.root, "Nova Nota", existing_students=student_names)
        if dialog.result:
            nome, porcentagem, data_prova = dialog.result
            
            self.check_regression(nome, porcentagem)
            
            try:
                self.conn.execute(
                    "INSERT INTO notas (nome, porcentagem, data_prova) VALUES (?, ?, ?)",
                    (nome, porcentagem, data_prova.strftime('%Y-%m-%d'))
                )
                self.conn.commit()
                
                self.refresh_displays()
                messagebox.showinfo("Sucesso", f"Nota registrada: {nome} - {porcentagem}%")
                
            except sqlite3.Error as e:
                messagebox.showerror("Erro", f"Erro ao salvar nota: {str(e)}")

    def import_excel(self):
        """Importar dados de arquivo Excel externo"""
        file_path = filedialog.askopenfilename(
            title="Selecionar arquivo Excel para importar",
            filetypes=[
                ("Arquivos Excel", "*.xlsx *.xls"),
                ("Todos os arquivos", "*.*")
            ]
        )
        
        if not file_path:
            return
        
        try:
            imported_df = pd.read_excel(file_path)
            
            if imported_df.empty:
                messagebox.showwarning("Aviso", "O arquivo Excel está vazio!")
                return
            
            column_mapping = self.show_column_mapping_dialog(imported_df.columns.tolist())
            if not column_mapping:
                return
            
            processed_data = self.process_imported_data(imported_df, column_mapping)
            
            if processed_data.empty:
                messagebox.showwarning("Aviso", "Nenhum dado válido foi encontrado para importar!")
                return
            
            choice = messagebox.askyesnocancel(
                "Modo de Importação",
                "Deseja ADICIONAR os dados aos existentes?\n\n"
                "• Sim: Adicionar aos dados atuais\n"
                "• Não: Substituir todos os dados atuais\n"
                "• Cancelar: Cancelar importação"
            )
            
            if choice is None:
                return
            elif not choice:
                self.conn.execute("DELETE FROM notas")
                self.conn.commit()
            
            records_inserted = 0
            for _, row in processed_data.iterrows():
                try:
                    self.conn.execute(
                        "INSERT INTO notas (nome, porcentagem, data_prova) VALUES (?, ?, ?)",
                        (row['nome'], row['porcentagem'], row['data_prova'].strftime('%Y-%m-%d'))
                    )
                    records_inserted += 1
                except sqlite3.Error as e:
                    print(f"Erro ao inserir registro: {e}")
                    continue
            
            self.conn.commit()
            self.refresh_displays()
            
            messagebox.showinfo(
                "Importação Concluída",
                f"Importados {records_inserted} registros com sucesso!\n\n"
                f"Arquivo: {os.path.basename(file_path)}"
            )
            
        except Exception as e:
            messagebox.showerror("Erro na Importação", f"Erro ao importar arquivo Excel:\n\n{str(e)}")

    def show_column_mapping_dialog(self, excel_columns):
        """Mostrar janela para mapear colunas do Excel"""
        dialog = ColumnMappingDialog(self.root, excel_columns)
        return dialog.result

    def process_imported_data(self, imported_df, column_mapping):
        """Processar dados importados com base no mapeamento de colunas"""
        try:
            processed_rows = []
            current_date = date.today()
            
            for index, row in imported_df.iterrows():
                try:
                    nome = str(row[column_mapping['nome']]).strip() if column_mapping['nome'] else ""
                    if not nome or nome.lower() in ['nan', 'none', '']:
                        continue
                    
                    if column_mapping['porcentagem']:
                        porcentagem_raw = row[column_mapping['porcentagem']]
                        if pd.isna(porcentagem_raw):
                            porcentagem = 0.0
                        else:
                            porcentagem_str = str(porcentagem_raw).replace('%', '').replace(',', '.')
                            porcentagem = float(porcentagem_str)
                            porcentagem = max(0.0, min(100.0, porcentagem))
                    else:
                        porcentagem = 0.0
                    
                    if column_mapping['data'] and column_mapping['data'] in row.index:
                        data_raw = row[column_mapping['data']]
                        if pd.isna(data_raw):
                            data_prova = current_date
                        else:
                            try:
                                if isinstance(data_raw, (pd.Timestamp, datetime)):
                                    data_prova = data_raw.date()
                                elif isinstance(data_raw, date):
                                    data_prova = data_raw
                                else:
                                    data_prova = pd.to_datetime(str(data_raw)).date()
                            except:
                                data_prova = current_date
                    else:
                        data_prova = current_date
                    
                    processed_rows.append({
                        'nome': nome,
                        'porcentagem': porcentagem,
                        'data_prova': pd.Timestamp(data_prova)
                    })
                    
                except Exception as row_error:
                    print(f"Erro ao processar linha {index + 1}: {row_error}")
                    continue
            
            return pd.DataFrame(processed_rows)
            
        except Exception as e:
            raise Exception(f"Erro ao processar dados: {str(e)}")

    def edit_selected(self):
        """Editar item selecionado"""
        selection = self.ui.history_tree.selection()
        if not selection:
            messagebox.showwarning("Aviso", "Selecione uma nota para editar!")
            return
        
        item = self.ui.history_tree.item(selection[0])
        values = item['values']
        grade_id = values[0]
        
        try:
            cursor = self.conn.execute(
                "SELECT nome, porcentagem, data_prova FROM notas WHERE id = ?",
                (grade_id,)
            )
            row = cursor.fetchone()
            if not row:
                messagebox.showerror("Erro", "Registro não encontrado!")
                return
            
            data_prova = datetime.strptime(row[2], '%Y-%m-%d').date()
            
            student_names = self.get_student_names()
            dialog = GradeDialog(self.root, "Editar Nota", 
                               (row[0], row[1], data_prova),
                               existing_students=student_names)
            
            if dialog.result:
                nome, porcentagem, nova_data = dialog.result
                
                self.conn.execute(
                    "UPDATE notas SET nome = ?, porcentagem = ?, data_prova = ? WHERE id = ?",
                    (nome, porcentagem, nova_data.strftime('%Y-%m-%d'), grade_id)
                )
                self.conn.commit()
                
                self.refresh_displays()
                messagebox.showinfo("Sucesso", "Nota atualizada com sucesso!")
                
        except sqlite3.Error as e:
            messagebox.showerror("Erro", f"Erro ao editar nota: {str(e)}")

    def delete_selected(self):
        """Excluir item selecionado"""
        selection = self.ui.history_tree.selection()
        if not selection:
            messagebox.showwarning("Aviso", "Selecione uma nota para excluir!")
            return
        
        if messagebox.askyesno("Confirmar", "Tem certeza que deseja excluir esta nota?"):
            item = self.ui.history_tree.item(selection[0])
            grade_id = item['values'][0]
            
            try:
                self.conn.execute("DELETE FROM notas WHERE id = ?", (grade_id,))
                self.conn.commit()
                
                self.refresh_displays()
                messagebox.showinfo("Sucesso", "Nota excluída com sucesso!")
                
            except sqlite3.Error as e:
                messagebox.showerror("Erro", f"Erro ao excluir nota: {str(e)}")

    def view_student_history(self):
        """Ver histórico completo de um aluno"""
        selection = self.ui.students_tree.selection()
        if not selection:
            messagebox.showwarning("Aviso", "Selecione um aluno!")
            return
        
        item = self.ui.students_tree.item(selection[0])
        student_name = item['values'][0]
        
        self.ui.notebook.select(1)
        self.ui.search_var.set(student_name)

    def clear_filters(self):
        """Limpar todos os filtros aplicados"""
        self.ui.search_var.set("")
        self.refresh_displays()
        self.ui.notebook.select(0)
        self.update_status("Filtros limpos - Exibindo todos os registros")

    def filter_students(self, *args):
        """Filtrar estudantes baseado na pesquisa e filtros"""
        self.refresh_displays()

    def refresh_displays(self):
        """Atualizar todas as exibições"""
        self.ui.update_students_tree(self)
        self.ui.update_history_tree(self)
        self.ui.update_statistics(self)

    def generate_report(self):
        """Gerar relatório detalhado"""
        try:
            cursor = self.conn.execute("SELECT COUNT(*) FROM notas")
            if cursor.fetchone()[0] == 0:
                messagebox.showinfo("Info", "Não há dados para gerar relatório!")
                return
            
            ReportWindow(self.root, self.conn)
            
        except sqlite3.Error as e:
            messagebox.showerror("Erro", f"Erro ao gerar relatório: {str(e)}")

    def backup_database(self):
        """Criar backup do banco de dados"""
        try:
            backup_path = filedialog.asksaveasfilename(
                title="Salvar backup do banco de dados",
                defaultextension=".db",
                filetypes=[
                    ("Banco SQLite", "*.db"),
                    ("Todos os arquivos", "*.*")
                ]
            )
            
            if not backup_path:
                return
            
            import shutil
            shutil.copy2(self.db_manager.db_path, backup_path)
            
            messagebox.showinfo("Sucesso", f"Backup criado com sucesso em:\n{backup_path}")
            
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao criar backup: {str(e)}")

    def update_status(self, message):
        """Atualizar barra de status"""
        self.ui.status_bar.config(text=message)
        self.root.after(3000, lambda: self.ui.status_bar.config(text="Conectado ao banco SQL - Pronto"))

    def on_closing(self):
        """Manipular fechamento da aplicação"""
        if messagebox.askokcancel("Sair", "Deseja realmente sair da aplicação?"):
            try:
                self.conn.close()
            except:
                pass
            self.root.destroy()