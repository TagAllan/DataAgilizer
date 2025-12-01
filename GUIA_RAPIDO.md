# Guia Rápido de Uso - Agilizador SQL

## Início Rápido

### 1. Instalação
```bash
pip install -r requisitos.txt
```

### 2. Execução
```bash
python run.py
```
ou
```bash
python src/main.py
```

## Passo a Passo

### Passo 1: Selecionar Arquivo Excel
- Clique em "Selecionar" na seção "Arquivo Excel"
- Escolha seu arquivo .xlsx ou .xls
- A aplicação carregará automaticamente as abas disponíveis

### Passo 2: Escolher a Aba
- Selecione a aba do Excel que contém os dados
- As colunas serão carregadas automaticamente na lista "Colunas Disponíveis"

### Passo 3: Configurar Diretório de Saída
- Clique em "Selecionar" na seção "Diretório de Saída"
- Escolha a pasta onde os arquivos SQL serão salvos

### Passo 4: Configurar Tabela e Operação
- **Nome da Tabela**: Digite o nome completo (ex: `schema.tabela`)
- **Operação**: Escolha entre UPDATE, INSERT ou DELETE

### Passo 5: Selecionar Colunas

#### Para UPDATE:
1. Selecione colunas na lista "Colunas Disponíveis"
2. Clique em "→ WHERE" para colunas de identificação principal
3. Clique em "→ AND" para condições adicionais
4. Clique em "→ UPDATE" para colunas que serão atualizadas

#### Para INSERT:
1. Selecione todas as colunas que serão inseridas
2. Clique em "→ UPDATE" (mesmo botão, mas para INSERT)
3. Opcionalmente, adicione colunas em WHERE/AND para gerar SELECT de validação

#### Para DELETE:
1. Selecione colunas na lista "Colunas Disponíveis"
2. Clique em "→ WHERE" e "→ AND" para identificar os registros a deletar

### Passo 6: Gerar Scripts
- Clique em "Gerar Scripts SQL"
- Aguarde o processamento
- Os arquivos serão salvos como `lote_1.sql`, `lote_2.sql`, etc.

## Dicas

- **Remover colunas**: Selecione uma coluna em qualquer lista de destino e clique em "← Remover"
- **Múltipla seleção**: Mantenha Ctrl pressionado para selecionar múltiplas colunas
- **Validação**: Sempre revise os scripts gerados antes de executar em produção
- **Backup**: Faça backup dos dados antes de executar UPDATE ou DELETE

## Importante

- Cada arquivo PL/SQL contém no máximo 1000 registros
- Os arquivos são gerados em **PL/SQL (Oracle)** com sintaxe adequada
- Os arquivos incluem SELECT de validação antes dos comandos (com "/" no final)
- UPDATE, INSERT e DELETE são envolvidos em blocos BEGIN/END com tratamento de exceções
- COMMIT automático em caso de sucesso, ROLLBACK em caso de erro
- Strings são automaticamente escapadas para segurança SQL/PL/SQL

## Solução de Problemas

**Erro ao carregar Excel:**
- Verifique se o arquivo não está aberto em outro programa
- Certifique-se de que o arquivo é um Excel válido (.xlsx ou .xls)

**Nenhuma coluna disponível:**
- Verifique se a aba selecionada contém dados
- Certifique-se de que a primeira linha contém cabeçalhos

**Erro ao gerar scripts:**
- Verifique se todas as colunas selecionadas existem nos dados
- Certifique-se de que o diretório de saída existe e tem permissão de escrita

