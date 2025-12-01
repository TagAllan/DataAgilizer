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
        self.root.geometry("1100x750")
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
        self.where_columns = []  # Agora contém tanto WHERE quanto AND
        self.update_columns = []
        
        # Mapeamento de colunas (Excel -> Banco)
        self.column_mapping: dict = {}  # {coluna_excel: coluna_banco}
        
        # Widgets de interface
        self.sheet_combo: Optional[ttk.Combobox] = None
        self.columns_listbox: Optional[tk.Listbox] = None
        
        # Containers com canvas para Condições e UPDATE (com scroll e campos ao lado)
        self.where_container: Optional[ttk.Frame] = None
        self.where_canvas: Optional[tk.Canvas] = None
        self.where_scroll_frame: Optional[ttk.Frame] = None
        
        self.update_container: Optional[ttk.Frame] = None
        self.update_canvas: Optional[tk.Canvas] = None
        self.update_scroll_frame: Optional[ttk.Frame] = None
        
        # Dicionários para armazenar widgets de mapeamento por coluna
        self.where_mapping_widgets: dict = {}  # {coluna_excel: (frame, entry_var)}
        self.update_mapping_widgets: dict = {}
        
        self._create_widgets()
        self._setup_logging()
    
    def _setup_logging(self):
        """Configura o sistema de logging."""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
    
    def _create_scrollable_list(self, parent: ttk.Frame, list_type: str):
        """Cria uma lista scrollável com campos de mapeamento ao lado de cada item."""
        # Canvas com scrollbar
        canvas = tk.Canvas(parent, highlightthickness=0)
        scrollbar = ttk.Scrollbar(parent, orient=tk.VERTICAL, command=canvas.yview)
        scroll_frame = ttk.Frame(canvas)
        
        scroll_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scroll_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        if list_type == "where":
            canvas.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
            canvas.configure(height=200)  # Altura maior para comportar WHERE e AND juntos
            scrollbar.grid(row=1, column=1, sticky=(tk.N, tk.S))
            self.where_canvas = canvas
            self.where_scroll_frame = scroll_frame
        elif list_type == "update":
            canvas.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=5, pady=5)
            canvas.configure(height=200)  # Altura igual para UPDATE/INSERT
            scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S), padx=(0, 5), pady=5)
            self.update_canvas = canvas
            self.update_scroll_frame = scroll_frame
        
        parent.columnconfigure(0, weight=1)
        
        # Bind mousewheel apenas quando o mouse estiver sobre o canvas
        def _on_mousewheel(event):
            if canvas.winfo_containing(event.x_root, event.y_root):
                canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        canvas.bind("<Enter>", lambda e: canvas.bind_all("<MouseWheel>", _on_mousewheel))
        canvas.bind("<Leave>", lambda e: canvas.unbind_all("<MouseWheel>"))
    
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
        columns_frame = ttk.LabelFrame(main_frame, text="Seleção de Colunas e Mapeamento", padding="10")
        columns_frame.grid(row=row, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=5)
        columns_frame.columnconfigure(0, weight=1)
        columns_frame.columnconfigure(1, weight=1)
        columns_frame.columnconfigure(2, weight=1)
        columns_frame.columnconfigure(3, weight=1)
        columns_frame.rowconfigure(1, weight=1)
        main_frame.rowconfigure(row, weight=1)
        
        # Colunas disponíveis
        ttk.Label(columns_frame, text="Colunas Disponíveis", width=25).grid(
            row=0, column=0, padx=5, pady=5
        )
        self.columns_listbox = tk.Listbox(columns_frame, height=8, selectmode=tk.EXTENDED)
        self.columns_listbox.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=5)
        scrollbar1 = ttk.Scrollbar(columns_frame, orient=tk.VERTICAL, command=self.columns_listbox.yview)
        scrollbar1.grid(row=1, column=0, sticky=(tk.E, tk.N, tk.S), padx=0)
        self.columns_listbox.configure(yscrollcommand=scrollbar1.set)
        
        # Botões de ação
        buttons_frame = ttk.Frame(columns_frame)
        buttons_frame.grid(row=1, column=1, padx=5, sticky=tk.N)
        
        ttk.Button(buttons_frame, text="→ CONDIÇÃO", 
                  command=lambda: self._move_columns(self.columns_listbox, "where"), width=20).pack(pady=3)
        ttk.Button(buttons_frame, text="→ UPDATE/INSERT", 
                  command=lambda: self._move_columns(self.columns_listbox, "update"), width=20).pack(pady=3)
        
        # Condições (WHERE e AND juntos) com mapeamento inline
        self.where_container = ttk.Frame(columns_frame)
        self.where_container.grid(row=0, column=2, rowspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), padx=5)
        self.where_container.columnconfigure(0, weight=1)
        self.where_container.rowconfigure(1, weight=1)
        
        ttk.Label(self.where_container, text="CONDIÇÕES (WHERE/AND)").grid(row=0, column=0, pady=5)
        self._create_scrollable_list(self.where_container, "where")
        
        # UPDATE/INSERT com mapeamento inline (no lugar do AND)
        self.update_container = ttk.LabelFrame(columns_frame, text="Colunas para UPDATE/INSERT")
        self.update_container.grid(row=0, column=3, rowspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), padx=5)
        self.update_container.columnconfigure(0, weight=1)
        self.update_container.rowconfigure(0, weight=1)
        
        self._create_scrollable_list(self.update_container, "update")
        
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
            self.where_columns = []
            self.update_columns = []
            self.column_mapping = {}
            self.where_mapping_widgets = {}
            self.update_mapping_widgets = {}
            
            # Limpa frames de mapeamento
            for widget in self.where_scroll_frame.winfo_children():
                widget.destroy()
            for widget in self.update_scroll_frame.winfo_children():
                widget.destroy()
            
            # Atualiza scroll regions
            for canvas in [self.where_canvas, self.update_canvas]:
                if canvas:
                    canvas.update_idletasks()
                    canvas.configure(scrollregion=canvas.bbox("all"))
            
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
    
    def _move_columns(self, source_listbox: tk.Listbox, target_type: str):
        """Move colunas selecionadas e cria campos de mapeamento inline."""
        selected_indices = source_listbox.curselection()
        if not selected_indices:
            return
        
        # Determina qual container usar
        if target_type == "where":
            target_list = self.where_columns
            scroll_frame = self.where_scroll_frame
            mapping_widgets = self.where_mapping_widgets
        elif target_type == "update":
            target_list = self.update_columns
            scroll_frame = self.update_scroll_frame
            mapping_widgets = self.update_mapping_widgets
        else:
            return
        
        selected_items = [source_listbox.get(i) for i in selected_indices]
        
        # Remove em ordem reversa para manter os índices corretos
        for i in reversed(selected_indices):
            item = source_listbox.get(i)
            if item not in target_list:
                target_list.append(item)
                source_listbox.delete(i)
                
                # Cria item com campo de mapeamento inline
                self._create_mapping_item(item, scroll_frame, target_type, mapping_widgets)
        
        # Atualiza scroll
        if target_type == "where" and self.where_canvas:
            self.where_canvas.update_idletasks()
            self.where_canvas.configure(scrollregion=self.where_canvas.bbox("all"))
        elif target_type == "update" and self.update_canvas:
            self.update_canvas.update_idletasks()
            self.update_canvas.configure(scrollregion=self.update_canvas.bbox("all"))
    
    def _create_mapping_item(self, excel_column: str, parent_frame: ttk.Frame, 
                             column_type: str, mapping_widgets: dict):
        """Cria um item com nome do Excel e campo de mapeamento ao lado."""
        # Frame para o item completo
        item_frame = ttk.Frame(parent_frame)
        row = len(parent_frame.winfo_children())
        item_frame.grid(row=row, column=0, sticky=(tk.W, tk.E), padx=2, pady=1)
        item_frame.columnconfigure(1, weight=1)
        
        # Label com nome da coluna do Excel (compacto, ~18 caracteres)
        display_text = excel_column[:18] + ("..." if len(excel_column) > 18 else "")
        label = ttk.Label(item_frame, text=display_text, width=18, anchor=tk.W)
        label.grid(row=0, column=0, padx=(0, 5), sticky=tk.W)
        # Tooltip com nome completo
        if len(excel_column) > 18:
            def show_tooltip(event):
                tooltip = tk.Toplevel()
                tooltip.wm_overrideredirect(True)
                tooltip.wm_geometry(f"+{event.x_root+10}+{event.y_root+10}")
                tk.Label(tooltip, text=excel_column, background="yellow", 
                        relief=tk.SOLID, borderwidth=1).pack()
                tooltip.after(3000, tooltip.destroy)
            label.bind("<Enter>", show_tooltip)
        
        # Campo de entrada para nome no banco (menor, ao lado, ~15 caracteres)
        var = tk.StringVar(value=excel_column)
        entry = ttk.Entry(item_frame, textvariable=var, width=15)
        entry.grid(row=0, column=1, padx=2, sticky=(tk.W, tk.E))
        
        # Botão de remover (pequeno)
        remove_btn = ttk.Button(item_frame, text="×", width=3, 
                               command=lambda: self._remove_single_item(excel_column, column_type, item_frame))
        remove_btn.grid(row=0, column=2, padx=(2, 0))
        
        # Armazena referências
        mapping_widgets[excel_column] = (item_frame, var)
        self.column_mapping[excel_column] = var
    
    
    def _remove_single_item(self, excel_column: str, column_type: str, item_frame: ttk.Frame):
        """Remove um único item da lista."""
        # Remove da lista apropriada
        if column_type == "where":
            if excel_column in self.where_columns:
                self.where_columns.remove(excel_column)
            if excel_column in self.where_mapping_widgets:
                del self.where_mapping_widgets[excel_column]
            canvas = self.where_canvas
        elif column_type == "update":
            if excel_column in self.update_columns:
                self.update_columns.remove(excel_column)
            if excel_column in self.update_mapping_widgets:
                del self.update_mapping_widgets[excel_column]
            canvas = self.update_canvas
        else:
            canvas = None
        
        # Remove do mapeamento
        if excel_column in self.column_mapping:
            del self.column_mapping[excel_column]
        
        # Remove o widget
        try:
            item_frame.destroy()
        except:
            pass
        
        # Adiciona de volta à lista de disponíveis
        if excel_column in self.available_columns and excel_column not in self.columns_listbox.get(0, tk.END):
            self.columns_listbox.insert(tk.END, excel_column)
        
        # Atualiza scroll region
        if canvas:
            canvas.update_idletasks()
            canvas.configure(scrollregion=canvas.bbox("all"))
    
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
            
            # Valida colunas (agora where_columns contém todas as condições)
            if not self.where_columns:
                messagebox.showerror("Erro", "Selecione pelo menos uma coluna para CONDIÇÕES")
                return
            
            operation = self.operation_type.get()
            if operation in ("UPDATE", "INSERT") and not self.update_columns:
                messagebox.showerror("Erro", f"Selecione pelo menos uma coluna para {operation}")
                return
            
            is_valid, error_msg = validate_column_selection(
                self.where_columns + self.update_columns, self.available_columns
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
            required_columns = self.where_columns + self.update_columns
            if not processor.validate_columns(data, required_columns):
                messagebox.showerror("Erro", "Algumas colunas selecionadas não existem nos dados")
                return
            
            # Divide em lotes
            batches = processor.split_into_batches(data)
            
            # Prepara mapeamento de colunas (Excel -> Banco)
            column_mapping = {}
            for excel_col in self.where_columns + self.update_columns:
                if excel_col in self.column_mapping:
                    # Se é StringVar, pega o valor
                    if isinstance(self.column_mapping[excel_col], tk.StringVar):
                        column_mapping[excel_col] = self.column_mapping[excel_col].get() or excel_col
                    else:
                        column_mapping[excel_col] = self.column_mapping[excel_col]
                else:
                    # Se não tem mapeamento, usa o nome do Excel
                    column_mapping[excel_col] = excel_col
            
            # Gera os arquivos SQL
            generator = SQLGenerator(self.table_name.get(), operation, column_mapping=column_mapping)
            output_dir = Path(self.output_directory.get())
            
            files_created = []
            for i, batch in enumerate(batches, 1):
                if operation == "UPDATE":
                    content = generator.generate_file_content(
                        batch, self.where_columns, update_columns=self.update_columns
                    )
                elif operation == "INSERT":
                    content = generator.generate_file_content(
                        batch, self.where_columns, insert_columns=self.update_columns
                    )
                else:  # DELETE
                    content = generator.generate_file_content(
                        batch, self.where_columns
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

