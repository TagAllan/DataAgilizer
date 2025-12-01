"""
Módulo responsável pela geração de scripts PL/SQL para Oracle.
"""

from typing import List, Dict, Any
import logging
import pandas as pd
from datetime import datetime

logger = logging.getLogger(__name__)


class SQLGenerator:
    """Classe para geração de scripts PL/SQL para Oracle."""
    
    def __init__(self, table_name: str, operation: str = "UPDATE", column_mapping: Dict[str, str] = None):
        """
        Inicializa o gerador de PL/SQL.
        
        Args:
            table_name: Nome da tabela de destino
            operation: Tipo de operação (UPDATE, INSERT, DELETE)
            column_mapping: Dicionário mapeando nomes de colunas do Excel para nomes no banco
                          {coluna_excel: coluna_banco}
        """
        self.table_name = table_name
        self.operation = operation.upper()
        self.max_records_per_file = 1000
        self.column_mapping = column_mapping or {}
    
    def _get_bank_column_name(self, excel_column: str) -> str:
        """
        Retorna o nome da coluna no banco de dados.
        
        Args:
            excel_column: Nome da coluna no Excel
            
        Returns:
            Nome da coluna no banco (mapeado ou o mesmo do Excel)
        """
        return self.column_mapping.get(excel_column, excel_column)
        
    def generate_select(self, where_conditions: List[Dict[str, Any]]) -> str:
        """
        Gera um comando SELECT para validação dos dados.
        
        Args:
            where_conditions: Lista de condições WHERE (cada item é um dict com 'column' e 'values')
            
        Returns:
            String com o comando SELECT
        """
        if not where_conditions:
            return "-- SELECT: Nenhuma condição WHERE definida\n"
        
        where_parts = []
        for condition in where_conditions:
            excel_column = condition['column']
            # Usa nome mapeado do banco
            column = self._get_bank_column_name(excel_column)
            values = condition['values']
            
            # Formata valores adequadamente
            formatted_values = []
            for value in values:
                formatted_value = self._format_value(value)
                formatted_values.append(formatted_value)
            
            if len(formatted_values) == 1:
                where_parts.append(f"{column} = {formatted_values[0]}")
            else:
                values_str = ', '.join(formatted_values)
                where_parts.append(f"{column} IN ({values_str})")
        
        where_clause = " AND ".join(where_parts)
        select_sql = f"SELECT * FROM {self.table_name} WHERE {where_clause};"
        
        return f"-- SELECT para validação antes da operação\n{select_sql}\n/"
    
    def generate_update(self, rows: List[Dict[str, Any]], 
                       where_columns: List[str],
                       update_columns: List[str]) -> str:
        """
        Gera comandos UPDATE para um conjunto de linhas.
        
        Args:
            rows: Lista de dicionários representando as linhas de dados
            where_columns: Lista de colunas para a cláusula WHERE
            update_columns: Lista de colunas a serem atualizadas
            
        Returns:
            String com os comandos UPDATE
        """
        if not rows:
            return ""
        
        updates = []
        for row in rows:
            # Monta a cláusula SET
            set_parts = []
            for excel_col in update_columns:
                bank_col = self._get_bank_column_name(excel_col)
                value = row.get(excel_col, 'NULL')
                formatted_value = self._format_value(value)
                set_parts.append(f"{bank_col} = {formatted_value}")
            
            set_clause = ", ".join(set_parts)
            
            # Monta a cláusula WHERE
            where_parts = []
            for excel_col in where_columns:
                bank_col = self._get_bank_column_name(excel_col)
                value = row.get(excel_col, 'NULL')
                formatted_value = self._format_value(value)
                where_parts.append(f"{bank_col} = {formatted_value}")
            
            where_clause = " AND ".join(where_parts)
            
            updates.append(f"UPDATE {self.table_name} SET {set_clause} WHERE {where_clause};")
        
        return "\n".join(updates)
    
    def generate_insert(self, rows: List[Dict[str, Any]], 
                       columns: List[str]) -> str:
        """
        Gera comandos INSERT para um conjunto de linhas.
        
        Args:
            rows: Lista de dicionários representando as linhas de dados
            columns: Lista de colunas a serem inseridas
            
        Returns:
            String com os comandos INSERT
        """
        if not rows:
            return ""
        
        inserts = []
        # Mapeia nomes das colunas para o banco
        bank_columns = [self._get_bank_column_name(col) for col in columns]
        columns_str = ", ".join(bank_columns)
        
        for row in rows:
            values = []
            for excel_col in columns:
                value = row.get(excel_col, 'NULL')
                formatted_value = self._format_value(value)
                values.append(formatted_value)
            
            values_str = ", ".join(values)
            inserts.append(f"INSERT INTO {self.table_name} ({columns_str}) VALUES ({values_str});")
        
        return "\n".join(inserts)
    
    def generate_delete(self, rows: List[Dict[str, Any]], 
                       where_columns: List[str]) -> str:
        """
        Gera comandos DELETE para um conjunto de linhas.
        
        Args:
            rows: Lista de dicionários representando as linhas de dados
            where_columns: Lista de colunas para a cláusula WHERE
            
        Returns:
            String com os comandos DELETE
        """
        if not rows:
            return ""
        
        deletes = []
        for row in rows:
            where_parts = []
            for excel_col in where_columns:
                bank_col = self._get_bank_column_name(excel_col)
                value = row.get(excel_col, 'NULL')
                formatted_value = self._format_value(value)
                where_parts.append(f"{bank_col} = {formatted_value}")
            
            where_clause = " AND ".join(where_parts)
            deletes.append(f"DELETE FROM {self.table_name} WHERE {where_clause};")
        
        return "\n".join(deletes)
    
    def generate_file_content(self, rows: List[Dict[str, Any]],
                             where_columns: List[str],
                             update_columns: List[str] = None,
                             insert_columns: List[str] = None) -> str:
        """
        Gera o conteúdo completo de um arquivo SQL.
        
        Args:
            rows: Lista de dicionários representando as linhas de dados
            where_columns: Lista de colunas para WHERE
            update_columns: Lista de colunas para UPDATE (se operação for UPDATE)
            insert_columns: Lista de colunas para INSERT (se operação for INSERT)
            
        Returns:
            String com o conteúdo completo do arquivo SQL
        """
        content = []
        
        # Adiciona comentário de cabeçalho
        content.append(f"-- ========================================")
        content.append(f"-- Script PL/SQL gerado automaticamente")
        content.append(f"-- Banco: Oracle Database")
        content.append(f"-- Tabela: {self.table_name}")
        content.append(f"-- Operação: {self.operation}")
        content.append(f"-- Registros: {len(rows)}")
        content.append(f"-- ========================================")
        content.append("")
        
        # Gera SELECT para validação
        where_conditions = []
        for excel_col in where_columns:
            values = [row.get(excel_col) for row in rows if row.get(excel_col) is not None]
            if values:
                where_conditions.append({'column': excel_col, 'values': list(set(values))})
        
        if where_conditions:
            content.append(self.generate_select(where_conditions))
            content.append("")
        
        # Gera o comando principal baseado na operação
        if self.operation == "UPDATE":
            if not update_columns:
                raise ValueError("Colunas de atualização não definidas para operação UPDATE")
            updates = self.generate_update(rows, where_columns, update_columns)
            content.append("-- Comandos UPDATE em PL/SQL")
            content.append("BEGIN")
            content.append(updates)
            content.append("  COMMIT;")
            content.append("EXCEPTION")
            content.append("  WHEN OTHERS THEN")
            content.append("    ROLLBACK;")
            content.append("    RAISE;")
            content.append("END;")
            content.append("/")
        
        elif self.operation == "INSERT":
            if not insert_columns:
                raise ValueError("Colunas de inserção não definidas para operação INSERT")
            inserts = self.generate_insert(rows, insert_columns)
            content.append("-- Comandos INSERT em PL/SQL")
            content.append("BEGIN")
            content.append(inserts)
            content.append("  COMMIT;")
            content.append("EXCEPTION")
            content.append("  WHEN OTHERS THEN")
            content.append("    ROLLBACK;")
            content.append("    RAISE;")
            content.append("END;")
            content.append("/")
        
        elif self.operation == "DELETE":
            deletes = self.generate_delete(rows, where_columns)
            content.append("-- Comandos DELETE em PL/SQL")
            content.append("BEGIN")
            content.append(deletes)
            content.append("  COMMIT;")
            content.append("EXCEPTION")
            content.append("  WHEN OTHERS THEN")
            content.append("    ROLLBACK;")
            content.append("    RAISE;")
            content.append("END;")
            content.append("/")
        
        else:
            raise ValueError(f"Operação '{self.operation}' não suportada")
        
        return "\n".join(content)
    
    def _format_value(self, value: Any) -> str:
        """
        Formata um valor para uso em SQL/PL/SQL Oracle.
        Trata especialmente datas para o formato TO_DATE do Oracle.
        
        Args:
            value: Valor a ser formatado
            
        Returns:
            String formatada para SQL/PL/SQL
        """
        # Trata valores nulos
        if value is None or (isinstance(value, float) and pd.isna(value)):
            return "NULL"
        
        # Trata números
        if isinstance(value, (int, float)) and not pd.isna(value):
            return str(value)
        
        # Trata datas (Timestamp do pandas ou datetime do Python)
        if isinstance(value, pd.Timestamp):
            # Timestamp do pandas
            if pd.notna(value):
                # Verifica se tem hora/minuto/segundo
                if value.hour == 0 and value.minute == 0 and value.second == 0:
                    # Apenas data
                    data_formatada = value.strftime('%d/%m/%Y')
                    return f"TO_DATE('{data_formatada}', 'DD/MM/YYYY')"
                else:
                    # Data com hora
                    data_formatada = value.strftime('%d/%m/%Y %H:%M:%S')
                    return f"TO_DATE('{data_formatada}', 'DD/MM/YYYY HH24:MI:SS')"
            else:
                return "NULL"
        
        elif isinstance(value, datetime):
            # datetime do Python
            # Verifica se tem hora/minuto/segundo
            if value.hour == 0 and value.minute == 0 and value.second == 0:
                # Apenas data
                data_formatada = value.strftime('%d/%m/%Y')
                return f"TO_DATE('{data_formatada}', 'DD/MM/YYYY')"
            else:
                # Data com hora
                data_formatada = value.strftime('%d/%m/%Y %H:%M:%S')
                return f"TO_DATE('{data_formatada}', 'DD/MM/YYYY HH24:MI:SS')"
        
        # Tenta detectar se é uma string que representa data
        # Formato comum: YYYY-MM-DD ou DD/MM/YYYY
        if isinstance(value, str):
            # Tenta parsear como data se parecer com formato de data
            try:
                # Tenta formato ISO (YYYY-MM-DD)
                if len(value) >= 10 and value[4] == '-' and value[7] == '-':
                    dt = datetime.strptime(value[:10], '%Y-%m-%d')
                    if len(value) > 10 and ' ' in value:
                        # Tem hora também
                        dt = datetime.strptime(value[:19], '%Y-%m-%d %H:%M:%S')
                        data_formatada = dt.strftime('%d/%m/%Y %H:%M:%S')
                        return f"TO_DATE('{data_formatada}', 'DD/MM/YYYY HH24:MI:SS')"
                    else:
                        # Apenas data
                        data_formatada = dt.strftime('%d/%m/%Y')
                        return f"TO_DATE('{data_formatada}', 'DD/MM/YYYY')"
                # Tenta formato brasileiro (DD/MM/YYYY)
                elif len(value) >= 10 and (value[2] == '/' and value[5] == '/'):
                    dt = datetime.strptime(value[:10], '%d/%m/%Y')
                    if len(value) > 10 and ' ' in value:
                        # Tem hora também
                        try:
                            dt = datetime.strptime(value[:19], '%d/%m/%Y %H:%M:%S')
                            data_formatada = dt.strftime('%d/%m/%Y %H:%M:%S')
                            return f"TO_DATE('{data_formatada}', 'DD/MM/YYYY HH24:MI:SS')"
                        except:
                            pass
                    # Apenas data
                    data_formatada = dt.strftime('%d/%m/%Y')
                    return f"TO_DATE('{data_formatada}', 'DD/MM/YYYY')"
            except (ValueError, AttributeError):
                # Não é uma data, trata como string normal
                pass
        
        # String normal: escapa aspas simples
        escaped = str(value).replace("'", "''")
        return f"'{escaped}'"

