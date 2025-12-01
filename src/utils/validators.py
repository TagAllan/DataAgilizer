"""
Módulo com funções de validação.
"""

import os
from typing import List, Tuple
import logging

logger = logging.getLogger(__name__)


def validate_excel_file(file_path: str) -> Tuple[bool, str]:
    """
    Valida se o arquivo Excel existe e é válido.
    
    Args:
        file_path: Caminho para o arquivo
        
    Returns:
        Tupla (é_válido, mensagem_erro)
    """
    if not file_path:
        return False, "Nenhum arquivo selecionado"
    
    if not os.path.exists(file_path):
        return False, "Arquivo não encontrado"
    
    if not file_path.lower().endswith(('.xlsx', '.xls')):
        return False, "Arquivo deve ser um Excel (.xlsx ou .xls)"
    
    return True, ""


def validate_output_directory(directory: str) -> Tuple[bool, str]:
    """
    Valida se o diretório de saída existe e é válido.
    
    Args:
        directory: Caminho para o diretório
        
    Returns:
        Tupla (é_válido, mensagem_erro)
    """
    if not directory:
        return False, "Nenhum diretório selecionado"
    
    if not os.path.exists(directory):
        try:
            os.makedirs(directory, exist_ok=True)
        except Exception as e:
            return False, f"Erro ao criar diretório: {str(e)}"
    
    if not os.path.isdir(directory):
        return False, "Caminho não é um diretório"
    
    return True, ""


def validate_table_name(table_name: str) -> Tuple[bool, str]:
    """
    Valida o nome da tabela.
    
    Args:
        table_name: Nome da tabela
        
    Returns:
        Tupla (é_válido, mensagem_erro)
    """
    if not table_name or not table_name.strip():
        return False, "Nome da tabela não pode estar vazio"
    
    # Validação básica de nome de tabela SQL
    if not all(c.isalnum() or c in ('.', '_') for c in table_name):
        return False, "Nome da tabela contém caracteres inválidos"
    
    return True, ""


def validate_column_selection(selected_columns: List[str], 
                             available_columns: List[str]) -> Tuple[bool, str]:
    """
    Valida se as colunas selecionadas estão disponíveis.
    
    Args:
        selected_columns: Lista de colunas selecionadas
        available_columns: Lista de colunas disponíveis
        
    Returns:
        Tupla (é_válido, mensagem_erro)
    """
    if not selected_columns:
        return False, "Nenhuma coluna selecionada"
    
    available_set = set(available_columns)
    selected_set = set(selected_columns)
    
    missing = selected_set - available_set
    if missing:
        return False, f"Colunas não encontradas: {', '.join(missing)}"
    
    return True, ""

