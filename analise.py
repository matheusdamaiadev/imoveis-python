
import csv
from collections import defaultdict

ARQUIVO = "imoveis.csv"
LIMITE_BAIRRO = 50

bairros = defaultdict(list)

# Ler os imóveis do CSV
with open(ARQUIVO, "r", encoding="utf-8") as arquivo:
    leitor = csv.DictReader(arquivo)

    for linha in leitor:
        bairros[linha["bairro"]].append(linha)

print("Total de imóveis carregados:", sum(len(lista) for lista in bairros.values()))
print("Total de bairros encontrados:", len(bairros))

bairros_analisados = 0

print("\n========== ANÁLISE DOS BAIRROS ==========")

for bairro, imoveis in sorted(bairros.items()):

    # Ignorar bairros com menos de 50 anúncios
    if len(imoveis) < LIMITE_BAIRRO:
        continue

    precos_m2_util = []
    precos_m2_geral = []
    melhores = []

    for imovel in imoveis:
        try:
            preco = float(imovel["preco"])
            area_util = float(imovel["area_util"] or 0)
            area_total = float(imovel["area_total"] or 0)

            if preco <= 0:
                continue

            # Calcular preço por m² útil
            if area_util > 0:
                preco_util = preco / area_util
                precos_m2_util.append(preco_util)

            # Calcular preço por m² geral
            if area_util > 0 and area_total > 0:
                area_media = (area_util + area_total) / 2
                preco_geral = preco / area_media

                precos_m2_geral.append(preco_geral)

                melhores.append({
                    "preco": preco,
                    "area_util": area_util,
                    "area_total": area_total,
                    "preco_geral": preco_geral,
                    "link": imovel["link"]
                })

        except ValueError:
            continue

    bairros_analisados += 1

    print("\n" + "=" * 50)
    print("BAIRRO:", bairro)
    print("Total de anúncios:", len(imoveis))

    if precos_m2_util:
        media_util = sum(precos_m2_util) / len(precos_m2_util)
        print(f"Média do m² útil: R$ {media_util:,.2f}")
    else:
        print("Média do m² útil: sem dados")

    if precos_m2_geral:
        media_geral = sum(precos_m2_geral) / len(precos_m2_geral)
        print(f"Média do m² geral: R$ {media_geral:,.2f}")
    else:
        print("Média do m² geral: sem dados")

    # Ordenar do menor para o maior preço por m² geral
    melhores.sort(key=lambda imovel: imovel["preco_geral"])

    print("\n3 MELHORES CONDIÇÕES DE COMPRA:")

    for i, imovel in enumerate(melhores[:3], start=1):
        print(f"\n{i}º lugar")
        print(f"Preço: R$ {imovel['preco']:,.2f}")
        print(f"Preço por m² geral: R$ {imovel['preco_geral']:,.2f}")
        print(f"Área útil: {imovel['area_util']} m²")
        print(f"Área total: {imovel['area_total']} m²")
        print("Link:", imovel["link"])

print("\n" + "=" * 50)
print("RESUMO")
print("Total de bairros encontrados:", len(bairros))
print("Bairros com pelo menos 50 anúncios:", bairros_analisados)
