"""
Janela de relatório detalhado do sistema
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import sqlite3
from datetime import datetime
from ..config import Styles


class ReportWindow:
    """Janela para exibir relatório detalhado"""
    
    def __init__(self, parent, conn):
        self.conn = conn
        
        # Criar janela de relatório
        self.window = tk.Toplevel(parent)
        self.window.title("Relatório Detalhado")
        self.window.geometry("800x600")
        self.window.transient(parent)
        
        self.create_report()

    def create_report(self):
        """Criar relatório detalhado"""
        # Frame principal com scroll
        main_frame = ttk.Frame(self.window)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Texto do relatório
        text_frame = ttk.Frame(main_frame)
        text_frame.pack(fill=tk.BOTH, expand=True)
        
        text_widget = tk.Text(text_frame, wrap=tk.WORD, font=Styles.SUBTITLE_FONT)
        scrollbar = ttk.Scrollbar(text_frame, orient=tk.VERTICAL, command=text_widget.yview)
        text_widget.configure(yscrollcommand=scrollbar.set)
        
        text_widget.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Gerar conteúdo do relatório
        report_content = self.generate_report_content()
        text_widget.insert(tk.END, report_content)
        text_widget.configure(state=tk.DISABLED)
        
        # Botão para salvar relatório
        ttk.Button(main_frame, text="Salvar Relatório", 
                  command=lambda: self.save_report(report_content)).pack(pady=(10, 0))

    def generate_report_content(self):
        """Gerar conteúdo do relatório"""
        report = "="*80 + "\n"
        report += "           RELATÓRIO DE DESEMPENHO DOS ALUNOS\n"
        report += "="*80 + "\n\n"
        
        # Data do relatório
        report += f"Data de Geração: {datetime.now().strftime('%d/%m/%Y às %H:%M')}\n\n"
        
        try:
            # Estatísticas gerais
            cursor = self.conn.execute("SELECT COUNT(DISTINCT nome) FROM notas")
            total_students = cursor.fetchone()[0]
            
            cursor = self.conn.execute("SELECT COUNT(*) FROM notas WHERE porcentagem > 0")
            total_grades = cursor.fetchone()[0]
            
            cursor = self.conn.execute("SELECT COUNT(*) FROM notas WHERE porcentagem = 0")
            total_absences = cursor.fetchone()[0]
            
            cursor = self.conn.execute("SELECT AVG(porcentagem), MAX(porcentagem), MIN(porcentagem) FROM notas WHERE porcentagem > 0")
            avg_result = cursor.fetchone()
            overall_avg = avg_result[0] or 0
            best_grade = avg_result[1] or 0
            worst_grade = avg_result[2] or 0
            
            report += "ESTATÍSTICAS GERAIS\n"
            report += "-" * 50 + "\n"
            report += f"Total de Alunos: {total_students}\n"
            report += f"Total de Notas Válidas: {total_grades}\n"
            report += f"Total de Ausências: {total_absences}\n"
            if overall_avg > 0:
                report += f"Média Geral: {overall_avg:.2f}% (apenas notas válidas)\n"
                report += f"Melhor Nota: {best_grade}%\n"
                report += f"Pior Nota: {worst_grade}%\n"
            else:
                report += f"Média Geral: Nenhuma nota válida registrada\n"
            report += "\n"
            
            # Relatório por aluno
            report += "DESEMPENHO POR ALUNO\n"
            report += "=" * 50 + "\n\n"
            
            # Query para dados dos alunos
            cursor = self.conn.execute("SELECT DISTINCT nome FROM notas ORDER BY nome")
            students = [row[0] for row in cursor.fetchall()]
            
            for nome in students:
                # Notas válidas do aluno
                cursor = self.conn.execute(
                    "SELECT porcentagem, data_prova FROM notas WHERE nome = ? AND porcentagem > 0 ORDER BY data_prova",
                    (nome,)
                )
                valid_grades = cursor.fetchall()
                
                # Ausências do aluno
                cursor = self.conn.execute(
                    "SELECT COUNT(*) FROM notas WHERE nome = ? AND porcentagem = 0",
                    (nome,)
                )
                absences = cursor.fetchone()[0]
                
                report += f"ALUNO: {nome}\n"
                report += "-" * 40 + "\n"
                
                if valid_grades:
                    grades_only = [grade[0] for grade in valid_grades]
                    avg = sum(grades_only) / len(grades_only)
                    best = max(grades_only)
                    worst = min(grades_only)
                    
                    report += f"   Número de avaliações válidas: {len(valid_grades)}\n"
                    report += f"   Número de ausências: {absences}\n"
                    report += f"   Média: {avg:.2f}% (apenas notas válidas)\n"
                    report += f"   Melhor nota: {best}%\n"
                    report += f"   Pior nota: {worst}%\n"
                    
                    # Tendência
                    if len(valid_grades) >= 2:
                        first_grade = valid_grades[0][0]
                        last_grade = valid_grades[-1][0]
                        
                        if last_grade > first_grade:
                            trend = "EVOLUINDO"
                        elif last_grade < first_grade:
                            trend = "EM QUEDA"
                        else:
                            trend = "ESTÁVEL"
                        
                        report += f"   Tendência geral: {trend}\n"
                        report += f"   Evolução: {first_grade}% → {last_grade}% "
                        report += f"({last_grade - first_grade:+.1f}%)\n"
                else:
                    report += f"   Apenas ausências registradas ({absences} ausências)\n"
                
                # Histórico completo
                cursor = self.conn.execute(
                    "SELECT porcentagem, data_prova FROM notas WHERE nome = ? ORDER BY data_prova",
                    (nome,)
                )
                all_data = cursor.fetchall()
                
                report += f"\n   Histórico Completo:\n"
                for porcentagem, data_prova in all_data:
                    if porcentagem > 0:
                        report += f"      {data_prova}: {porcentagem}%\n"
                    else:
                        report += f"      {data_prova}: Ausente (0%)\n"
                
                report += "\n" + "="*50 + "\n\n"
            
            # Análise de desempenho
            report += "ANÁLISE DE DESEMPENHO\n"
            report += "=" * 50 + "\n\n"
            
            if total_grades > 0:
                # Top 5 melhores médias
                cursor = self.conn.execute("""
                    SELECT nome, AVG(porcentagem) as media
                    FROM notas 
                    WHERE porcentagem > 0
                    GROUP BY nome
                    ORDER BY media DESC
                    LIMIT 5
                """)
                top_students = cursor.fetchall()
                
                report += "TOP 5 MELHORES MÉDIAS (apenas notas válidas):\n"
                for i, (nome, media) in enumerate(top_students, 1):
                    report += f"   {i}. {nome}: {media:.2f}%\n"
                
                # Alunos que precisam de atenção
                cursor = self.conn.execute("""
                    SELECT nome, AVG(porcentagem) as media
                    FROM notas 
                    WHERE porcentagem > 0
                    GROUP BY nome
                    HAVING media < 70
                    ORDER BY media ASC
                """)
                low_performers = cursor.fetchall()
                
                report += "\nALUNOS QUE PRECISAM DE ATENÇÃO:\n"
                if low_performers:
                    for nome, media in low_performers:
                        report += f"   {nome}: {media:.2f}% (abaixo de 70%)\n"
                else:
                    report += "   Todos os alunos estão com média acima de 70%!\n"
                
                # Análise de ausências
                if total_absences > 0:
                    cursor = self.conn.execute("""
                        SELECT nome, COUNT(*) as ausencias
                        FROM notas
                        WHERE porcentagem = 0
                        GROUP BY nome
                        ORDER BY ausencias DESC
                        LIMIT 10
                    """)
                    absence_data = cursor.fetchall()
                    
                    report += "\nANÁLISE DE AUSÊNCIAS:\n"
                    report += f"   Total de ausências no sistema: {total_absences}\n"
                    report += "   Alunos com mais ausências:\n"
                    for nome, ausencias in absence_data:
                        report += f"      {nome}: {ausencias} ausência(s)\n"
            
            report += "\n" + "="*80 + "\n"
            report += "Relatório gerado automaticamente pelo Sistema de Acompanhamento de Alunos\n"
            report += "* Banco de dados SQLite utilizado para armazenamento\n"
            report += "* Notas 0% são consideradas ausências e não entram nos cálculos de média\n"
            report += "="*80 + "\n"
            
        except sqlite3.Error as e:
            report += f"\nERRO ao gerar relatório: {str(e)}\n"
        
        return report

    def save_report(self, content):
        """Salvar relatório em arquivo"""
        filename = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Arquivo de texto", "*.txt"), ("Todos os arquivos", "*.*")],
            title="Salvar Relatório"
        )
        
        if filename:
            try:
                with open(filename, 'w', encoding='utf-8') as file:
                    file.write(content)
                messagebox.showinfo("Sucesso", f"Relatório salvo em: {filename}")
            except Exception as e:
                messagebox.showerror("Erro", f"Erro ao salvar relatório: {str(e)}")