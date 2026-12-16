import sqlite3
from datetime import datetime

conexao = sqlite3.connect("farmacia.db")
cursor = conexao.cursor()

cursor.execute("""
    CREATE TABLE IF NOT EXISTS medicamentos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nome TEXT,
        lote TEXT,
        quantidade INTEGER,
        validade TEXT
    )
""")
conexao.commit()

while True:
    print("\n=== CONTROLE DE FARMÁCIA ===")
    print("1 - Cadastrar remédio")
    print("2 - Ver estoque e alertas")
    print("3 - Dar baixa no estoque")
    print("4 - Excluir lote")
    print("5 - Buscar remédio por nome")
    print("6 - Sair")
    opcao = input("Escolha: ")

    if opcao == "1":
        nome = input("Nome do remédio: ")
        lote = input("Número do lote: ")
        quantidade = int(input("Quantidade: "))
        data_texto = input("Validade (DD/MM/AAAA): ")

        datetime.strptime(data_texto, "%d/%m/%Y")

        cursor.execute(
            "INSERT INTO medicamentos (nome, lote, quantidade, validade) VALUES (?, ?, ?, ?)",
            (nome, lote, quantidade, data_texto)
        )
        conexao.commit()
        print("✅ Salvo no banco de dados!")

    elif opcao == "2":
        print("\n--- SEU ESTOQUE ---")
        hoje = datetime.now().date()

        cursor.execute("SELECT id, nome, lote, quantidade, validade FROM medicamentos")
        itens = cursor.fetchall()

        if not itens:
            print("Nenhum medicamento cadastrado ainda.")

        for item in itens:
            id_item, nome, lote, quantidade, data_texto = item
            validade = datetime.strptime(data_texto, "%d/%m/%Y").date()
            dias = (validade - hoje).days

            print(f"\n[ID: {id_item}] 💊 {nome} | Lote: {lote} | Qtd: {quantidade} | Val: {data_texto}")

            if quantidade <= 5:
                print("   📉 ALERTA: Estoque baixo!")

            if dias < 0:
                print(f"   🚨 ALERTA: VENCIDO há {abs(dias)} dias!")
            elif dias <= 30:
                print(f"   ⚠️ ALERTA: Vence em {dias} dias!")

    elif opcao == "3":
        id_item = int(input("Digite o ID do medicamento para dar baixa: "))
        qtd_baixa = int(input("Quantas unidades saíram? "))

        cursor.execute(
            "UPDATE medicamentos SET quantidade = MAX(0, quantidade - ?) WHERE id = ?",
            (qtd_baixa, id_item)
        )
        conexao.commit()

        if cursor.rowcount > 0:
            print("✅ Baixa registrada com sucesso!")
        else:
            print("❌ Nenhum medicamento encontrado com esse ID.")

    elif opcao == "4":
        id_item = int(input("Digite o ID do lote que deseja excluir: "))

        cursor.execute("DELETE FROM medicamentos WHERE id = ?", (id_item,))
        conexao.commit()

        if cursor.rowcount > 0:
            print("🗑️ Lote excluído do banco de dados!")
        else:
            print("❌ Nenhum medicamento encontrado com esse ID.")

    elif opcao == "5":
        termo = input("Digite o nome (ou parte do nome) do remédio: ").strip()
        hoje = datetime.now().date()

        cursor.execute(
            "SELECT id, nome, lote, quantidade, validade FROM medicamentos WHERE nome LIKE ?",
            (f"%{termo}%",)
        )
        itens = cursor.fetchall()

        print(f"\n--- RESULTADOS PARA '{termo}' ---")
        if not itens:
            print("Nenhum medicamento encontrado.")

        for item in itens:
            id_item, nome, lote, quantidade, data_texto = item
            validade = datetime.strptime(data_texto, "%d/%m/%Y").date()
            dias = (validade - hoje).days

            print(f"\n[ID: {id_item}] 💊 {nome} | Lote: {lote} | Qtd: {quantidade} | Val: {data_texto}")

            if quantidade <= 5:
                print("   📉 ALERTA: Estoque baixo!")

            if dias < 0:
                print(f"   🚨 ALERTA: VENCIDO há {abs(dias)} dias!")
            elif dias <= 30:
                print(f"   ⚠️ ALERTA: Vence em {dias} dias!")

    elif opcao == "6":
        print("Saindo...")
        conexao.close()
        break
