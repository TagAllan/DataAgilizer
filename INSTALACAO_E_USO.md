# Guia de Instalação e Uso - Agilizador SQL

## O que você precisa fazer para usar em outro computador

### Passo 1: Copiar os arquivos

1. Copie toda a pasta `Agilizador` para o computador do serviço
2. Você pode copiar via:
   - Pen drive
   - Rede compartilhada
   - Email (compactado em ZIP)
   - Qualquer outro método

### Passo 2: Verificar se tem Python instalado

1. Abra o **Prompt de Comando** (cmd) ou **PowerShell**
2. Digite:
```bash
python --version
```

**Se aparecer algo como `Python 3.8.x` ou superior:**
Python já está instalado! Pule para o Passo 3.

**Se aparecer erro ou "não reconhecido":**
Precisa instalar Python. Vá para o Passo 2.1.

#### Passo 2.1: Instalar Python (se necessário)

1. Acesse: https://www.python.org/downloads/
2. Baixe a versão mais recente (3.8 ou superior)
3. **IMPORTANTE**: Durante a instalação, marque a opção:
   - **"Add Python to PATH"** ou **"Adicionar Python ao PATH"**
4. Clique em "Install Now" e aguarde
5. Após instalar, feche e abra novamente o Prompt de Comando
6. Teste novamente: `python --version`

### Passo 3: Instalar as dependências

1. Abra o **Prompt de Comando** ou **PowerShell**
2. Navegue até a pasta do programa:
```bash
cd C:\caminho\para\Agilizador
```
   (Substitua pelo caminho real onde você copiou a pasta)

3. Instale as bibliotecas necessárias:
```bash
python -m pip install --upgrade pip
python -m pip install -r requisitos.txt
```

4. Aguarde a instalação terminar (pode demorar alguns minutos)

### Passo 4: Executar o programa

Você tem **duas opções**:

#### Opção A: Executar pelo Prompt de Comando

1. Abra o **Prompt de Comando** ou **PowerShell**
2. Navegue até a pasta:
```bash
cd C:\caminho\para\Agilizador
```
3. Execute:
```bash
python run.py
```

#### Opção B: Criar um atalho (mais fácil)

1. Clique com o botão direito na pasta `Agilizador`
2. Crie um novo arquivo de texto chamado `EXECUTAR.bat`
3. Abra esse arquivo e cole este conteúdo:
```batch
@echo off
cd /d "%~dp0"
python run.py
pause
```
4. Salve o arquivo
5. Agora é só dar **duplo clique** em `EXECUTAR.bat` para abrir o programa!

## Interface Gráfica

Quando executar, abrirá uma janela com interface gráfica contendo:

- Seleção de arquivo Excel
- Escolha de aba do Excel
- Seleção de pasta de destino
- Configuração de tabela e operação
- Seleção de colunas (WHERE, AND, UPDATE)
- Botão para gerar os scripts SQL

## Solução de Problemas

### Erro: "python não é reconhecido"
- **Solução**: Python não está instalado ou não está no PATH
- Reinstale o Python marcando "Add Python to PATH"

### Erro: "No module named 'pandas'"
- **Solução**: As dependências não foram instaladas
- Execute: `python -m pip install -r requisitos.txt`

### Erro: "No module named 'tkinter'"
- **Solução**: Tkinter não vem instalado em algumas versões do Python
- No Windows geralmente vem instalado, mas se não funcionar:
  - Reinstale o Python e marque "tcl/tk" durante a instalação

### A janela não abre
- Verifique se há erros no Prompt de Comando
- Tente executar: `python src/main.py` diretamente

### Erro ao ler arquivo Excel
- Verifique se o arquivo não está aberto em outro programa
- Certifique-se de que é um arquivo .xlsx ou .xls válido

## Resumo Rápido

1. Copiar pasta `Agilizador`
2. Instalar Python (se necessário)
3. Abrir Prompt de Comando na pasta
4. Executar: `python -m pip install -r requisitos.txt`
5. Executar: `python run.py`
6. Usar a interface gráfica!

## Dica Extra: Criar Atalho na Área de Trabalho

1. Clique com botão direito em `EXECUTAR.bat`
2. Selecione "Enviar para" → "Área de trabalho (criar atalho)"
3. Agora você pode executar direto da área de trabalho!

---

**Pronto! Agora você pode usar o Agilizador SQL em qualquer computador!**


