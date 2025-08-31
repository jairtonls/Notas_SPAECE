"""
Widget Combobox com funcionalidade de autocompletar
"""

import tkinter as tk
from tkinter import ttk


class AutoCompleteCombobox(ttk.Combobox):
    """Combobox com funcionalidade de autocompletar"""
    
    def __init__(self, parent, suggestions=None, *args, **kwargs):
        super().__init__(parent, *args, **kwargs)
        
        self.suggestions = suggestions or []
        self.var = self['textvariable']
        if self.var == '':
            self.var = self['textvariable'] = tk.StringVar()
        
        # Configurar events
        self.bind('<KeyRelease>', self.on_keyrelease)
        self.bind('<Button-1>', self.on_click)
        self.bind('<ButtonRelease-1>', self.on_button_release)
        
        # Configurar estado
        self['state'] = 'normal'
        
    def set_suggestions(self, suggestions):
        """Atualizar lista de sugestões"""
        self.suggestions = suggestions or []
        
    def on_keyrelease(self, event):
        """Lidar com eventos de tecla solta"""
        # Ignorar teclas especiais
        if event.keysym in ('Up', 'Down', 'Left', 'Right', 'Tab', 
                           'Return', 'Escape', 'Control_L', 'Control_R',
                           'Alt_L', 'Alt_R', 'Shift_L', 'Shift_R'):
            return
            
        # Obter texto atual
        current_text = self.get().lower()
        
        if len(current_text) >= 2:  # Começar autocompletar após 2 caracteres
            # Filtrar sugestões
            matching = [s for s in self.suggestions if current_text in s.lower()]
            
            # Atualizar valores do combobox
            if matching:
                self['values'] = matching
                # Abrir dropdown se houver correspondências
                if not self.tk.call(self._name, 'current') == -1:
                    self.event_generate('<Down>')
            else:
                self['values'] = []
        else:
            # Mostrar todas as sugestões se texto for muito curto
            self['values'] = self.suggestions
    
    def on_click(self, event):
        """Lidar com clique do mouse"""
        # Mostrar todas as sugestões quando clicar na seta
        if not self.get():
            self['values'] = self.suggestions
    
    def on_button_release(self, event):
        """Lidar com soltura do botão do mouse"""
        # Verificar se clicou na seta do dropdown
        if event.x > self.winfo_width() - 20:  # Área aproximada da seta
            self['values'] = self.suggestions
            self.event_generate('<Down>')