
import csv
import re
import time
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

BASE = "https://www.chavesnamao.com.br"
URL = BASE + "/casas-a-venda/sc-joinville/"

arquivo = "imoveis.csv"
limite = 2500

campos = [
    "preco", "area_util", "area_total", "quartos",
    "suites", "banheiros", "garagens", "bairro", "link"
]

links_salvos = []
total = 0

# Verificar imóveis que já estão no CSV
try:
    with open(arquivo, "r", encoding="utf-8") as f:
        leitor = csv.DictReader(f)

        for imovel in leitor:
            link = imovel["link"]

            if link not in links_salvos:
                links_salvos.append(link)

            try:
                if (
                    float(imovel["preco"]) >= 10000
                    and float(imovel["area_util"]) > 0
                    and float(imovel["area_total"]) > 0
                    and imovel["bairro"]
                ):
                    total += 1
            except ValueError:
                continue

except FileNotFoundError:
    pass

print("Imóveis válidos já salvos:", total)

# Abrir CSV para adicionar novos imóveis
with open(arquivo, "a", newline="", encoding="utf-8") as f:
    escritor = csv.DictWriter(f, fieldnames=campos)

    if total == 0 and not links_salvos:
        escritor.writeheader()

    pagina = 1
    pagina_anterior = []

    while total < limite:

        resposta = requests.get(
            URL,
            params={"pg": pagina},
            headers={"User-Agent": "Mozilla/5.0"},
            timeout=20
        )

        soup = BeautifulSoup(resposta.text, "html.parser")

        links = []

        # Encontrar os links dos anúncios
        for anuncio in soup.select('a[href*="/imovel/"]'):
            link = urljoin(BASE, anuncio["href"].split("?")[0])

            if link not in links:
                links.append(link)

        if not links or links == pagina_anterior:
            break

        pagina_anterior = links.copy()

        print("Página:", pagina, "| Anúncios:", len(links))

        for link in links:

            if total >= limite:
                break

            if link in links_salvos:
                continue

            links_salvos.append(link)

            try:
                resposta = requests.get(
                    link,
                    headers={"User-Agent": "Mozilla/5.0"},
                    timeout=20
                )

                html = resposta.text

                padroes = {
                    "preco": r'\\"rawPrice\\":(\d+)',
                    "area_total": r'\\"area\\":\{\\"total\\":\\"(\d+)\\"',
                    "area_util": r'\\"area\\":\{.*?\\"useful\\":\\"(\d+)\\"',
                    "quartos": r'\\"bedrooms\\":(\d+)',
                    "suites": r'\\"suites\\":(\d+)',
                    "banheiros": r'\\"bathrooms\\":(\d+)',
                    "garagens": r'\\"parkingSpaces\\":(\d+)',
                    "bairro": r'\\"location\\":\{.*?\\"neighborhood\\":\{\\"id\\":\d+,\\"name\\":\\"([^"\\]+)'
                }

                dados = {}

                for campo, padrao in padroes.items():
                    resultado = re.search(padrao, html)

                    if resultado:
                        dados[campo] = resultado.group(1)
                    else:
                        dados[campo] = ""

                dados["link"] = link

                # Verificar se os dados são válidos
                if (
                    not dados["preco"]
                    or int(dados["preco"]) < 10000
                    or not dados["area_util"]
                    or not dados["area_total"]
                    or not dados["bairro"]
                ):
                    continue

                escritor.writerow(dados)
                f.flush()

                total += 1

            except (requests.RequestException, ValueError):
                continue

            time.sleep(0.4)

        pagina += 1
        time.sleep(1)

print("\nColeta finalizada!")
print("Total de imóveis válidos:", total)
