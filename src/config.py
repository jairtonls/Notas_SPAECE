"""
Configurações e constantes da aplicação
"""


class Colors:
    """Cores utilizadas na aplicação"""
    PRIMARY = '#4a9eff'
    SUCCESS = '#22c55e'
    WARNING = '#f59e0b'
    DANGER = '#ef4444'
    SECONDARY = '#9ca3af'
    LIGHT = '#f8fafc'
    WHITE = '#ffffff'
    DARK_BACKGROUND = '#1e1e1e'
    CARD_BACKGROUND = '#2d2d2d'
    TEXT_PRIMARY = '#f0f2f5'
    TEXT_SECONDARY = '#F5D36D'
    STATUS_BG = '#e5e7eb'
    STATUS_FG = '#374151'


class Styles:
    """Estilos da aplicação"""
    
    TITLE_FONT = ('Segoe UI', 18, 'bold')
    SUBTITLE_FONT = ('Segoe UI', 10)
    LABEL_FONT = ('Segoe UI', 10, 'bold')
    NORMAL_FONT = ('Segoe UI', 9)
    SMALL_FONT = ('Segoe UI', 8)


class Config:
    """Configurações gerais da aplicação"""
    
    # Configurações da janela
    WINDOW_TITLE = "Sistema de Acompanhamento de Alunos"
    
    # Configurações do banco
    DB_NAME = "dados_alunos.db"
    
    # Configurações de interface
    CONTROL_PANEL_WIDTH = 350
    TREEVIEW_HEIGHT = 15
    HISTORY_TREEVIEW_HEIGHT = 20
    ALERTS_TEXT_HEIGHT = 6
    
    # Larguras das colunas
    COLUMN_WIDTHS = {
        "Nome": 200,
        "Última Nota": 100,
        "Média": 80,
        "Total Provas": 100,
        "Tendência": 100,
        "Última Data": 120,
        "ID": 50,
        "Porcentagem": 100,
        "Data da Prova": 120
    }