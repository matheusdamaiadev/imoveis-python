
import csv
from collections import defaultdict

limite_bairro = 50
imoveis = []

# Ler os imóveis do CSV
with open("imoveis.csv", "r", encoding="utf-8") as arquivo:
    leitor = csv.DictReader(arquivo)

    for linha in leitor:
        linha["preco"] = float(linha["preco"] or 0)
        linha["area_util"] = float(linha["area_util"] or 0)
        linha["area_total"] = float(linha["area_total"] or 0)

        # Ignorar anúncios com dados inválidos ou preço suspeito
        if (
            linha["preco"] >= 10000
            and linha["area_util"] > 0
            and linha["area_total"] > 0
            and linha["bairro"]
        ):
            imoveis.append(linha)

print("Total de imóveis válidos:", len(imoveis))

# Separar imóveis por bairro
bairros = defaultdict(list)

for imovel in imoveis:
    bairro = imovel["bairro"]
    bairros[bairro].append(imovel)

print("Total de bairros encontrados:", len(bairros))

# Analisar os bairros
print("\n========== ANÁLISE DOS BAIRROS ==========")

bairros_analisados = 0

for bairro, lista_imoveis in bairros.items():

    if len(lista_imoveis) < limite_bairro:
        continue

    precos_m2_util = []
    precos_m2_geral = []

    for imovel in lista_imoveis:
        preco = imovel["preco"]
        area_util = imovel["area_util"]
        area_total = imovel["area_total"]

        preco_m2_util = preco / area_util
        area_media = (area_util + area_total) / 2
        preco_m2_geral = preco / area_media

        precos_m2_util.append(preco_m2_util)
        precos_m2_geral.append(preco_m2_geral)

        imovel["preco_m2_geral"] = preco_m2_geral

    media_util = sum(precos_m2_util) / len(precos_m2_util)
    media_geral = sum(precos_m2_geral) / len(precos_m2_geral)

    bairros_analisados += 1

    print("\nBAIRRO:", bairro)
    print("Anúncios válidos:", len(lista_imoveis))
    print(f"Média por m² útil: R$ {media_util:,.2f}")
    print(f"Média por m² geral: R$ {media_geral:,.2f}")

    # Ordenar pelos três menores preços por m² geral
    imoveis_ordenados = sorted(
        lista_imoveis,
        key=lambda imovel: imovel["preco_m2_geral"]
    )

    print("\nTRÊS MELHORES CONDIÇÕES DE COMPRA:")

    for posicao, imovel in enumerate(imoveis_ordenados[:3], start=1):
        print(f"\n{posicao}º lugar")
        print(f"Preço: R$ {imovel['preco']:,.2f}")
        print("Área útil:", imovel["area_util"], "m²")
        print("Área total:", imovel["area_total"], "m²")
        print(f"Preço por m² geral: R$ {imovel['preco_m2_geral']:,.2f}")
        print("Link:", imovel["link"])

# Resumo final
print("\n========== RESUMO ==========")
print("Total de imóveis válidos:", len(imoveis))
print("Total de bairros:", len(bairros))
print("Bairros analisados:", bairros_analisados)

print("\nQUANTIDADE DE IMÓVEIS VÁLIDOS POR BAIRRO:")

for bairro, lista_imoveis in sorted(
    bairros.items(),
    key=lambda item: len(item[1]),
    reverse=True
):
    print(bairro, "-", len(lista_imoveis), "anúncios")
