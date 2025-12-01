"""
Módulo responsável pelo processamento e organização dos dados.
"""

import pandas as pd
from typing import List, Dict, Any
import logging

logger = logging.getLogger(__name__)


class DataProcessor:
    """Classe para processamento e organização de dados."""
    
    def __init__(self, max_records_per_file: int = 1000):
        """
        Inicializa o processador de dados.
        
        Args:
            max_records_per_file: Número máximo de registros por arquivo
        """
        self.max_records_per_file = max_records_per_file
    
    def dataframe_to_dict_list(self, df: pd.DataFrame) -> List[Dict[str, Any]]:
        """
        Converte um DataFrame em uma lista de dicionários.
        
        Args:
            df: DataFrame a ser convertido
            
        Returns:
            Lista de dicionários, onde cada dicionário representa uma linha
        """
        # Remove linhas completamente vazias
        df = df.dropna(how='all')
        
        # Converte para dicionário, tratando valores NaN
        records = []
        for _, row in df.iterrows():
            record = {}
            for col in df.columns:
                value = row[col]
                # Converte NaN para None
                if pd.isna(value):
                    record[col] = None
                else:
                    record[col] = value
            records.append(record)
        
        return records
    
    def split_into_batches(self, data: List[Dict[str, Any]]) -> List[List[Dict[str, Any]]]:
        """
        Divide os dados em lotes de tamanho máximo definido.
        
        Args:
            data: Lista de dicionários representando os dados
            
        Returns:
            Lista de lotes, onde cada lote é uma lista de dicionários
        """
        batches = []
        for i in range(0, len(data), self.max_records_per_file):
            batch = data[i:i + self.max_records_per_file]
            batches.append(batch)
        
        logger.info(f"Dados divididos em {len(batches)} lote(s) de até {self.max_records_per_file} registros")
        return batches
    
    def validate_columns(self, data: List[Dict[str, Any]], 
                        required_columns: List[str]) -> bool:
        """
        Valida se todas as colunas necessárias estão presentes nos dados.
        
        Args:
            data: Lista de dicionários representando os dados
            required_columns: Lista de colunas obrigatórias
            
        Returns:
            True se todas as colunas estão presentes, False caso contrário
        """
        if not data:
            return False
        
        available_columns = set(data[0].keys())
        required_set = set(required_columns)
        
        missing = required_set - available_columns
        if missing:
            logger.error(f"Colunas faltando: {missing}")
            return False
        
        return True


