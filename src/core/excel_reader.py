"""
Módulo responsável pela leitura e processamento de arquivos Excel.
"""

import pandas as pd
from typing import List, Dict, Optional
import logging

logger = logging.getLogger(__name__)


class ExcelReader:
    """Classe para leitura e processamento de arquivos Excel."""
    
    def __init__(self, file_path: str):
        """
        Inicializa o leitor de Excel.
        
        Args:
            file_path: Caminho para o arquivo Excel
        """
        self.file_path = file_path
        self.excel_file = None
        self.sheet_names = []
        
    def load(self) -> bool:
        """
        Carrega o arquivo Excel e identifica as abas disponíveis.
        
        Returns:
            True se o arquivo foi carregado com sucesso, False caso contrário
        """
        try:
            self.excel_file = pd.ExcelFile(self.file_path)
            self.sheet_names = self.excel_file.sheet_names
            logger.info(f"Arquivo Excel carregado: {len(self.sheet_names)} aba(s) encontrada(s)")
            return True
        except Exception as e:
            logger.error(f"Erro ao carregar arquivo Excel: {str(e)}")
            raise Exception(f"Erro ao carregar arquivo Excel: {str(e)}")
    
    def get_sheet_names(self) -> List[str]:
        """
        Retorna a lista de nomes das abas do Excel.
        
        Returns:
            Lista com os nomes das abas
        """
        return self.sheet_names
    
    def read_sheet(self, sheet_name: str) -> pd.DataFrame:
        """
        Lê uma aba específica do Excel.
        
        Args:
            sheet_name: Nome da aba a ser lida
            
        Returns:
            DataFrame com os dados da aba
        """
        try:
            if sheet_name not in self.sheet_names:
                raise ValueError(f"Aba '{sheet_name}' não encontrada no arquivo")
            
            df = pd.read_excel(self.excel_file, sheet_name=sheet_name)
            # Remove linhas completamente vazias
            df = df.dropna(how='all')
            logger.info(f"Aba '{sheet_name}' lida: {len(df)} linhas encontradas")
            return df
        except Exception as e:
            logger.error(f"Erro ao ler aba '{sheet_name}': {str(e)}")
            raise
    
    def get_columns(self, sheet_name: str) -> List[str]:
        """
        Retorna a lista de colunas de uma aba específica.
        
        Args:
            sheet_name: Nome da aba
            
        Returns:
            Lista com os nomes das colunas
        """
        try:
            df = self.read_sheet(sheet_name)
            return df.columns.tolist()
        except Exception as e:
            logger.error(f"Erro ao obter colunas da aba '{sheet_name}': {str(e)}")
            raise
    
    def get_data_count(self, sheet_name: str) -> int:
        """
        Retorna o número de linhas de dados em uma aba.
        
        Args:
            sheet_name: Nome da aba
            
        Returns:
            Número de linhas
        """
        try:
            df = self.read_sheet(sheet_name)
            return len(df)
        except Exception as e:
            logger.error(f"Erro ao contar linhas da aba '{sheet_name}': {str(e)}")
            return 0


