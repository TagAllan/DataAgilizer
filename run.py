"""
Script de execução simplificado para o Agilizador SQL.
Execute este arquivo para iniciar a aplicação.
"""

import sys
import os

# Adiciona o diretório raiz ao path para importações
root_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, root_dir)

from src.main import main

if __name__ == "__main__":
    main()

