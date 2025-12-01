dados = """
1234	1234	ABCD	4321
1234	1234	ABCD	4321
1234	1234	ABCD	4321
"""


# Variaveis
update = []
select = []
id_select_1 = []
id_select_2 = []
id_select_3 = []

nome_tabela = 'neosde.tb_exemplo'       # Nome tabela que ocorrera o update
cond_um  = 'id_1_exemplo'               # Where
cond_dois = 'id_2_exemplo'              # And 1
cond_tres = 'id_3_exemplo'              # And 2
nome_altera = 'mudanca_exemplo'         # Nome do campo que sera atualizado

dados_brutos = dados  # Pega a string bruta

# 1. Divide em linhas, limpando espaços e removendo linhas vazias
linhas = [linha.strip() for linha in dados_brutos.strip().split('\n') if linha.strip()]

# 2. Divide em blocos de até 1000 linhas
tamanho_bloco = 1000
blocos = [linhas[i:i + tamanho_bloco] for i in range(0, len(linhas), tamanho_bloco)]

# 3. Monta os updates e os selects
for i, bloco in enumerate(blocos):
    for linha in bloco:

        parte = linha.split('\t')           # Responsavel por dividir os dados fornecidos em partes para identificação do que é cada dado // Está configurado para dados em partes!!
        if len(parte) >= 2:
            part_1 = parte[0]               # Where
            part_2 = parte[1]               # And 1
            part_3 = parte[2]               # And 2
            altera = parte[3]               # A atualização a ser feita!

            id_select_1.append(f"{part_1}")
            id_select_2.append(f"{part_2}")
            id_select_3.append(f"'{part_3}'")
            update.append(
                f"UPDATE {nome_tabela} SET {nome_altera} = {altera} WHERE {cond_um} = {part_1} AND {cond_dois} IN ({part_2}) AND {cond_tres} IN ({part_3});"
            )
    # 4. Gerando e salvando o SQL       
    dado_formatados_1 = ', '.join(id_select_1)
    dado_formatados_2 = ', '.join(id_select_2)
    dado_formatados_3 = ', '.join(id_select_3)
    id_select_1 = []
    id_select_2 = []
    id_select_3 = []
    select.append(
        f"SELECT * FROM {nome_tabela} WHERE {cond_um} in ({dado_formatados_1}) AND {cond_dois} in ({dado_formatados_2}) AND {cond_tres} in ({dado_formatados_3});"
        )
    select_str = "\n" .join(select) + "\n"
    select = []
    update_str = "\nBEGIN\n" + '\n'.join(update) + "\nEND;"
    update = []
    sql = select_str + "\n\n\n" + update_str
    with open(f"ScriptUpdates_{i}.sql", "w") as arquivo_sql:            # Cria um arquivo com os selects e os updates para cada bloco(até mil) 
        arquivo_sql.write(sql)


