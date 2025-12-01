"""
Ponto de entrada principal da aplicação Agilizador SQL.
"""

import tkinter as tk
import sys
import os

# Adiciona o diretório raiz ao path para importações
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.gui.main_window import MainWindow


def main():
    """Função principal que inicia a aplicação."""
    root = tk.Tk()
    app = MainWindow(root)
    root.mainloop()


if __name__ == "__main__":
    main()


