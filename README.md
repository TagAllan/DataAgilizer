# Agilizador SQL

Aplicação completa e profissional para geração automatizada de scripts **PL/SQL (Oracle)** a partir de planilhas Excel. Desenvolvida para facilitar operações de massa (INSERT, UPDATE, DELETE) no Oracle SQL Developer, respeitando a limitação de 1000 registros por arquivo.

## Características

- **Interface Gráfica Completa**: Interface intuitiva e moderna construída com Tkinter
- **Leitura Automática de Excel**: Identifica automaticamente abas e colunas
- **Geração Inteligente de SQL**: Cria scripts organizados com SELECT de validação e comandos SQL
- **Processamento em Lotes**: Divide automaticamente em arquivos de até 1000 registros
- **Múltiplas Operações**: Suporta UPDATE, INSERT e DELETE
- **Código Organizado**: Estrutura modular e profissional, pronta para expansão

## Requisitos

- Python 3.8 ou superior
- Bibliotecas listadas em `requisitos.txt`

## Instalação

1. Clone ou baixe este repositório

2. Instale as dependências:
```bash
pip install -r requisitos.txt
```

## Como Usar

1. Execute a aplicação:
```bash
python src/main.py
```

2. **Selecione o arquivo Excel**: Clique em "Selecionar" na seção "Arquivo Excel" e escolha seu arquivo .xlsx ou .xls

3. **Escolha a aba**: Selecione a aba do Excel que contém os dados que deseja processar

4. **Selecione o diretório de saída**: Escolha a pasta onde os arquivos SQL serão salvos

5. **Configure a tabela**:
   - Digite o nome da tabela de destino (ex: `dominio.tabela`)
   - Escolha a operação: UPDATE, INSERT ou DELETE

6. **Selecione as colunas**:
   - **WHERE/AND**: Colunas que serão usadas como condições nas cláusulas WHERE e AND
   - **CONDIÇÕES**: Após a inserção das condições, neste campo voce podera dizer qual o nome dela da tabela.
   - **UPDATE/INSERT**: Colunas que serão atualizadas (UPDATE) ou inseridas (INSERT)
   - **UPDATE/INSERT**: Após a inserção das colunas, neste campo voce podera dizer qual o nome dela na tabela.

7. **Gere os scripts**: Clique em "Gerar Scripts SQL" e aguarde o processamento

## Estrutura do Projeto

```
Agilizador/
├── src/
│   ├── main.py                 # Ponto de entrada da aplicação
│   ├── core/
│   │   ├── excel_reader.py     # Leitura de arquivos Excel
│   │   ├── sql_generator.py    # Geração de scripts SQL
│   │   └── data_processor.py   # Processamento de dados
│   ├── gui/
│   │   └── main_window.py      # Interface gráfica principal
│   └── utils/
│       └── validators.py       # Funções de validação
├── requisitos.txt            # Dependências do projeto
└── README.md                   # Este arquivo
```

## Formato dos Arquivos Gerados

Cada arquivo PL/SQL gerado (`lote_1.sql`, `lote_2.sql`, etc.) contém:

1. **Comentários de cabeçalho** com informações sobre a operação
2. **SELECT de validação** para consultar os registros antes/depois (com "/" no final para execução no Oracle)
3. **Blocos PL/SQL** (UPDATE, INSERT ou DELETE) com tratamento de exceções e COMMIT/ROLLBACK

### Exemplo de arquivo gerado (UPDATE):

```sql
-- ========================================
-- Script PL/SQL gerado automaticamente
-- Banco: Oracle Database
-- Tabela: schema.tabela
-- Operação: UPDATE
-- Registros: 1000
-- ========================================

-- SELECT para validação antes da operação
SELECT * FROM schema.tabela WHERE coluna1 IN (1, 2, 3) AND coluna2 IN ('A', 'B', 'C');
/

-- Comandos UPDATE em PL/SQL
BEGIN
  UPDATE schema.tabela SET coluna3 = 'valor1' WHERE coluna1 = 1 AND coluna2 = 'A';
  UPDATE schema.tabela SET coluna3 = 'valor2' WHERE coluna1 = 2 AND coluna2 = 'B';
  ...
  COMMIT;
EXCEPTION
  WHEN OTHERS THEN
    ROLLBACK;
    RAISE;
END;
/
```

## Casos de Uso

### UPDATE em Massa
- Selecione colunas para WHERE/AND (identificação dos registros)
- Selecione colunas para UPDATE (campos a serem atualizados)
- Gere os scripts e execute no Oracle SQL Developer

### INSERT em Massa
- Selecione colunas para WHERE/AND (opcional, para validação)
- Selecione todas as colunas para INSERT
- Gere os scripts e execute no Oracle SQL Developer

### DELETE em Massa
- Selecione colunas para WHERE/AND (identificação dos registros a deletar)
- Gere os scripts e execute no Oracle SQL Developer

## Observações Importantes

- O Oracle SQL Developer tem limitação de processar até 1000 registros por vez
- A aplicação divide automaticamente os dados em lotes de 1000 registros
- Cada lote é salvo em um arquivo separado (`lote_1.sql`, `lote_2.sql`, etc.)
- Os scripts são gerados em **PL/SQL** com blocos BEGIN/END, tratamento de exceções e COMMIT/ROLLBACK
- O caractere "/" no final dos blocos é necessário para execução no Oracle SQL Developer
- Sempre revise os scripts gerados antes de executar em produção
- Faça backup dos dados antes de executar operações de UPDATE ou DELETE

## Segurança

- A aplicação escapa automaticamente caracteres especiais em strings SQL/PL/SQL
- Validações são realizadas antes de gerar os scripts
- Blocos PL/SQL incluem tratamento de exceções com ROLLBACK automático em caso de erro
- Sempre revise os scripts antes de executar em ambiente de produção

## Desenvolvimento

O código foi desenvolvido seguindo boas práticas:
- Estrutura modular e organizada
- Separação de responsabilidades
- Tratamento de erros robusto
- Logging para debugging
- Código comentado e documentado

## Licença

Este projeto é de código aberto e está disponível para uso livre.

## Contribuições

Contribuições são bem-vindas! Sinta-se à vontade para abrir issues ou pull requests.

---

**Desenvolvido para facilitar operações SQL em massa**

