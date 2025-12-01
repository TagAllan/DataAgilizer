"""
Módulo da interface gráfica principal.
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from pathlib import Path
from typing import List, Optional
import logging
import os

from ..core.excel_reader import ExcelReader
from ..core.sql_generator import SQLGenerator
from ..core.data_processor import DataProcessor
from ..utils.validators import (
    validate_excel_file, validate_output_directory, 
    validate_table_name, validate_column_selection
)

logger = logging.getLogger(__name__)


class MainWindow:
    """Classe principal da interface gráfica."""
    
    def __init__(self, root: tk.Tk):
        """
        Inicializa a janela principal.
        
        Args:
            root: Instância da janela Tkinter
        """
        self.root = root
        self.root.title("Agilizador SQL - Gerador de Scripts SQL")
        self.root.geometry("900x800")
        self.root.resizable(True, True)
        
        # Variáveis de estado
        self.excel_file_path = tk.StringVar()
        self.output_directory = tk.StringVar()
        self.selected_sheet = tk.StringVar()
        self.table_name = tk.StringVar(value="")
        self.operation_type = tk.StringVar(value="UPDATE")
        
        # Componentes
        self.excel_reader: Optional[ExcelReader] = None
        self.available_columns: List[str] = []
        
        # Listas de seleção
        self.where_columns = []
        self.and_columns = []
        self.update_columns = []
        
        # Widgets de interface
        self.sheet_combo: Optional[ttk.Combobox] = None
        self.columns_listbox: Optional[tk.Listbox] = None
        self.where_listbox: Optional[tk.Listbox] = None
        self.and_listbox: Optional[tk.Listbox] = None
        self.update_listbox: Optional[tk.Listbox] = None
        
        self._create_widgets()
        self._setup_logging()
    
    def _setup_logging(self):
        """Configura o sistema de logging."""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
    
    def _create_widgets(self):
        """Cria todos os widgets da interface."""
        # Frame principal com scroll
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        
        row = 0
        
        # Título
        title_label = ttk.Label(main_frame, text="Agilizador SQL", 
                               font=("Arial", 16, "bold"))
        title_label.grid(row=row, column=0, columnspan=3, pady=(0, 20))
        row += 1
        
        # Seção: Arquivo Excel
        file_frame = ttk.LabelFrame(main_frame, text="Arquivo Excel", padding="10")
        file_frame.grid(row=row, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=5)
        file_frame.columnconfigure(1, weight=1)
        
        ttk.Label(file_frame, text="Arquivo:").grid(row=0, column=0, sticky=tk.W, padx=5)
        ttk.Entry(file_frame, textvariable=self.excel_file_path, state="readonly", width=50).grid(
            row=0, column=1, sticky=(tk.W, tk.E), padx=5
        )
        ttk.Button(file_frame, text="Selecionar", command=self._select_excel_file).grid(
            row=0, column=2, padx=5
        )
        row += 1
        
        # Seção: Seleção de Aba
        sheet_frame = ttk.LabelFrame(main_frame, text="Aba do Excel", padding="10")
        sheet_frame.grid(row=row, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=5)
        sheet_frame.columnconfigure(1, weight=1)
        
        ttk.Label(sheet_frame, text="Aba:").grid(row=0, column=0, sticky=tk.W, padx=5)
        self.sheet_combo = ttk.Combobox(sheet_frame, textvariable=self.selected_sheet, 
                                       state="readonly", width=47)
        self.sheet_combo.grid(row=0, column=1, sticky=(tk.W, tk.E), padx=5)
        self.sheet_combo.bind("<<ComboboxSelected>>", self._on_sheet_selected)
        row += 1
        
        # Seção: Diretório de Saída
        output_frame = ttk.LabelFrame(main_frame, text="Diretório de Saída", padding="10")
        output_frame.grid(row=row, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=5)
        output_frame.columnconfigure(1, weight=1)
        
        ttk.Label(output_frame, text="Pasta:").grid(row=0, column=0, sticky=tk.W, padx=5)
        ttk.Entry(output_frame, textvariable=self.output_directory, state="readonly", width=50).grid(
            row=0, column=1, sticky=(tk.W, tk.E), padx=5
        )
        ttk.Button(output_frame, text="Selecionar", command=self._select_output_directory).grid(
            row=0, column=2, padx=5
        )
        row += 1
        
        # Seção: Configurações da Tabela
        table_frame = ttk.LabelFrame(main_frame, text="Configurações da Tabela", padding="10")
        table_frame.grid(row=row, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=5)
        table_frame.columnconfigure(1, weight=1)
        
        ttk.Label(table_frame, text="Nome da Tabela:").grid(row=0, column=0, sticky=tk.W, padx=5)
        ttk.Entry(table_frame, textvariable=self.table_name, width=50).grid(
            row=0, column=1, sticky=(tk.W, tk.E), padx=5
        )
        
        ttk.Label(table_frame, text="Operação:").grid(row=1, column=0, sticky=tk.W, padx=5, pady=5)
        operation_frame = ttk.Frame(table_frame)
        operation_frame.grid(row=1, column=1, sticky=tk.W, padx=5)
        ttk.Radiobutton(operation_frame, text="UPDATE", variable=self.operation_type, 
                       value="UPDATE").pack(side=tk.LEFT, padx=5)
        ttk.Radiobutton(operation_frame, text="INSERT", variable=self.operation_type, 
                       value="INSERT").pack(side=tk.LEFT, padx=5)
        ttk.Radiobutton(operation_frame, text="DELETE", variable=self.operation_type, 
                       value="DELETE").pack(side=tk.LEFT, padx=5)
        row += 1
        
        # Seção: Seleção de Colunas
        columns_frame = ttk.LabelFrame(main_frame, text="Seleção de Colunas", padding="10")
        columns_frame.grid(row=row, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=5)
        columns_frame.columnconfigure(0, weight=1)
        columns_frame.columnconfigure(1, weight=1)
        columns_frame.columnconfigure(2, weight=1)
        columns_frame.columnconfigure(3, weight=1)
        columns_frame.rowconfigure(1, weight=1)
        main_frame.rowconfigure(row, weight=1)
        
        # Colunas disponíveis
        ttk.Label(columns_frame, text="Colunas Disponíveis").grid(
            row=0, column=0, padx=5, pady=5
        )
        self.columns_listbox = tk.Listbox(columns_frame, height=10, selectmode=tk.EXTENDED)
        self.columns_listbox.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=5)
        scrollbar1 = ttk.Scrollbar(columns_frame, orient=tk.VERTICAL, command=self.columns_listbox.yview)
        scrollbar1.grid(row=1, column=0, sticky=(tk.E, tk.N, tk.S), padx=0)
        self.columns_listbox.configure(yscrollcommand=scrollbar1.set)
        
        # Botões de ação
        buttons_frame = ttk.Frame(columns_frame)
        buttons_frame.grid(row=1, column=1, padx=10)
        
        ttk.Button(buttons_frame, text="→ WHERE", 
                  command=lambda: self._move_columns(self.columns_listbox, self.where_listbox, self.where_columns)).pack(pady=5)
        ttk.Button(buttons_frame, text="→ AND", 
                  command=lambda: self._move_columns(self.columns_listbox, self.and_listbox, self.and_columns)).pack(pady=5)
        ttk.Button(buttons_frame, text="→ UPDATE", 
                  command=lambda: self._move_columns(self.columns_listbox, self.update_listbox, self.update_columns)).pack(pady=5)
        ttk.Button(buttons_frame, text="← Remover", 
                  command=self._remove_selected).pack(pady=5)
        
        # WHERE
        ttk.Label(columns_frame, text="WHERE (Condições)").grid(
            row=0, column=2, padx=5, pady=5
        )
        self.where_listbox = tk.Listbox(columns_frame, height=10)
        self.where_listbox.grid(row=1, column=2, sticky=(tk.W, tk.E, tk.N, tk.S), padx=5)
        
        # AND
        ttk.Label(columns_frame, text="AND (Condições Adicionais)").grid(
            row=0, column=3, padx=5, pady=5
        )
        self.and_listbox = tk.Listbox(columns_frame, height=10)
        self.and_listbox.grid(row=1, column=3, sticky=(tk.W, tk.E, tk.N, tk.S), padx=5)
        
        # UPDATE/INSERT
        update_label_text = "Colunas para UPDATE/INSERT"
        ttk.Label(columns_frame, text=update_label_text).grid(
            row=2, column=0, columnspan=2, padx=5, pady=(10, 5)
        )
        self.update_listbox = tk.Listbox(columns_frame, height=5)
        self.update_listbox.grid(row=3, column=0, columnspan=2, sticky=(tk.W, tk.E), padx=5, pady=5)
        
        row += 1
        
        # Botão de processamento
        process_button = ttk.Button(main_frame, text="Gerar Scripts SQL", 
                                   command=self._process_data, style="Accent.TButton")
        process_button.grid(row=row, column=0, columnspan=3, pady=20)
        row += 1
    
    def _select_excel_file(self):
        """Abre diálogo para seleção de arquivo Excel."""
        file_path = filedialog.askopenfilename(
            title="Selecionar arquivo Excel",
            filetypes=[("Arquivos Excel", "*.xlsx *.xls"), ("Todos os arquivos", "*.*")]
        )
        
        if file_path:
            is_valid, error_msg = validate_excel_file(file_path)
            if not is_valid:
                messagebox.showerror("Erro", error_msg)
                return
            
            self.excel_file_path.set(file_path)
            self._load_excel_file()
    
    def _load_excel_file(self):
        """Carrega o arquivo Excel e atualiza a interface."""
        try:
            self.excel_reader = ExcelReader(self.excel_file_path.get())
            self.excel_reader.load()
            
            sheets = self.excel_reader.get_sheet_names()
            self.sheet_combo['values'] = sheets
            
            if sheets:
                self.selected_sheet.set(sheets[0])
                self._on_sheet_selected()
            
            messagebox.showinfo("Sucesso", f"Arquivo carregado: {len(sheets)} aba(s) encontrada(s)")
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao carregar arquivo Excel:\n{str(e)}")
            logger.error(f"Erro ao carregar Excel: {str(e)}")
    
    def _on_sheet_selected(self, event=None):
        """Atualiza a lista de colunas quando uma aba é selecionada."""
        if not self.excel_reader or not self.selected_sheet.get():
            return
        
        try:
            sheet_name = self.selected_sheet.get()
            self.available_columns = self.excel_reader.get_columns(sheet_name)
            
            # Atualiza a listbox de colunas disponíveis
            self.columns_listbox.delete(0, tk.END)
            for col in self.available_columns:
                self.columns_listbox.insert(tk.END, col)
            
            # Limpa as seleções
            self.where_listbox.delete(0, tk.END)
            self.and_listbox.delete(0, tk.END)
            self.update_listbox.delete(0, tk.END)
            self.where_columns = []
            self.and_columns = []
            self.update_columns = []
            
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao ler aba:\n{str(e)}")
            logger.error(f"Erro ao ler aba: {str(e)}")
    
    def _select_output_directory(self):
        """Abre diálogo para seleção de diretório de saída."""
        directory = filedialog.askdirectory(title="Selecionar pasta de destino")
        
        if directory:
            is_valid, error_msg = validate_output_directory(directory)
            if not is_valid:
                messagebox.showerror("Erro", error_msg)
                return
            
            self.output_directory.set(directory)
    
    def _move_columns(self, source_listbox: tk.Listbox, target_listbox: tk.Listbox, target_list: List[str]):
        """Move colunas selecionadas de uma listbox para outra."""
        selected_indices = source_listbox.curselection()
        if not selected_indices:
            return
        
        selected_items = [source_listbox.get(i) for i in selected_indices]
        
        # Remove em ordem reversa para manter os índices corretos
        for i in reversed(selected_indices):
            item = source_listbox.get(i)
            if item not in target_list:
                target_list.append(item)
                target_listbox.insert(tk.END, item)
                source_listbox.delete(i)
    
    def _remove_selected(self):
        """Remove colunas selecionadas das listboxes de destino."""
        for listbox, column_list in [
            (self.where_listbox, self.where_columns),
            (self.and_listbox, self.and_columns),
            (self.update_listbox, self.update_columns)
        ]:
            selected_indices = listbox.curselection()
            if selected_indices:
                # Remove em ordem reversa para manter os índices corretos
                for i in reversed(selected_indices):
                    item = listbox.get(i)
                    if item in column_list:
                        column_list.remove(item)
                    listbox.delete(i)
                    # Adiciona de volta à lista de disponíveis
                    if item in self.available_columns and item not in self.columns_listbox.get(0, tk.END):
                        self.columns_listbox.insert(tk.END, item)
    
    def _process_data(self):
        """Processa os dados e gera os arquivos SQL."""
        try:
            # Validações
            is_valid, error_msg = validate_excel_file(self.excel_file_path.get())
            if not is_valid:
                messagebox.showerror("Erro", f"Arquivo Excel inválido: {error_msg}")
                return
            
            is_valid, error_msg = validate_output_directory(self.output_directory.get())
            if not is_valid:
                messagebox.showerror("Erro", f"Diretório de saída inválido: {error_msg}")
                return
            
            is_valid, error_msg = validate_table_name(self.table_name.get())
            if not is_valid:
                messagebox.showerror("Erro", f"Nome da tabela inválido: {error_msg}")
                return
            
            if not self.selected_sheet.get():
                messagebox.showerror("Erro", "Selecione uma aba do Excel")
                return
            
            # Valida colunas
            all_where_columns = self.where_columns + self.and_columns
            if not all_where_columns:
                messagebox.showerror("Erro", "Selecione pelo menos uma coluna para WHERE")
                return
            
            operation = self.operation_type.get()
            if operation in ("UPDATE", "INSERT") and not self.update_columns:
                messagebox.showerror("Erro", f"Selecione pelo menos uma coluna para {operation}")
                return
            
            is_valid, error_msg = validate_column_selection(
                all_where_columns + self.update_columns, self.available_columns
            )
            if not is_valid:
                messagebox.showerror("Erro", error_msg)
                return
            
            # Carrega os dados
            sheet_name = self.selected_sheet.get()
            df = self.excel_reader.read_sheet(sheet_name)
            
            # Processa os dados
            processor = DataProcessor(max_records_per_file=1000)
            data = processor.dataframe_to_dict_list(df)
            
            if not data:
                messagebox.showerror("Erro", "Nenhum dado encontrado na aba selecionada")
                return
            
            # Valida colunas nos dados
            required_columns = all_where_columns + self.update_columns
            if not processor.validate_columns(data, required_columns):
                messagebox.showerror("Erro", "Algumas colunas selecionadas não existem nos dados")
                return
            
            # Divide em lotes
            batches = processor.split_into_batches(data)
            
            # Gera os arquivos SQL
            generator = SQLGenerator(self.table_name.get(), operation)
            output_dir = Path(self.output_directory.get())
            
            files_created = []
            for i, batch in enumerate(batches, 1):
                if operation == "UPDATE":
                    content = generator.generate_file_content(
                        batch, all_where_columns, update_columns=self.update_columns
                    )
                elif operation == "INSERT":
                    content = generator.generate_file_content(
                        batch, all_where_columns, insert_columns=self.update_columns
                    )
                else:  # DELETE
                    content = generator.generate_file_content(
                        batch, all_where_columns
                    )
                
                filename = f"lote_{i}.sql"
                file_path = output_dir / filename
                
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(content)
                
                files_created.append(filename)
            
            # Mensagem de sucesso
            message = f"Scripts SQL gerados com sucesso!\n\n"
            message += f"Total de arquivos: {len(files_created)}\n"
            message += f"Total de registros: {len(data)}\n"
            message += f"Diretório: {output_dir}\n\n"
            message += f"Arquivos criados:\n" + "\n".join(files_created[:10])
            if len(files_created) > 10:
                message += f"\n... e mais {len(files_created) - 10} arquivo(s)"
            
            messagebox.showinfo("Sucesso", message)
            logger.info(f"Scripts SQL gerados: {len(files_created)} arquivos")
            
        except Exception as e:
            error_msg = f"Erro ao processar dados:\n{str(e)}"
            messagebox.showerror("Erro", error_msg)
            logger.error(f"Erro ao processar: {str(e)}", exc_info=True)

