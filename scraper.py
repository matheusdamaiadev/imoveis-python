
import csv
import re
import time
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

BASE = "https://www.chavesnamao.com.br"
URL = BASE + "/casas-a-venda/sc-joinville/?pg="
ARQUIVO = "imoveis.csv"
LIMITE = 2500

CAMPOS = [
    "preco", "area_util", "area_total", "quartos",
    "suites", "banheiros", "garagens", "bairro", "link"
]

headers = {"User-Agent": "Mozilla/5.0"}
links_salvos = set()

try:
    with open(ARQUIVO, encoding="utf-8") as arquivo:
        links_salvos = {
            linha["link"] for linha in csv.DictReader(arquivo)
        }
except FileNotFoundError:
    pass


def buscar(padrao, texto):
    resultado = re.search(padrao, texto)

    if resultado:
        return resultado.group(1)

    return ""


def extrair(html, link):
    preco = buscar(r'\\"rawPrice\\":(\d+)', html)

    area = buscar(r'\\"area\\":\{([^{}]*)\}', html)
    area_util = buscar(r'\\"useful\\":\\"?(\d+)', area)
    area_total = buscar(r'\\"total\\":\\"?(\d+)', area)

    quartos = buscar(r'\\"bedrooms\\":\{[^{}]*\\"count\\":(null|\d+)', html)
    suites = buscar(r'\\"suites\\":\{[^{}]*\\"count\\":(null|\d+)', html)
    banheiros = buscar(r'\\"bathrooms\\":\{[^{}]*\\"count\\":(null|\d+)', html)
    garagens = buscar(r'\\"garages\\":\{[^{}]*\\"count\\":(null|\d+)', html)

    bairro = buscar(
        r'\\"neighborhood\\":\{\\"id\\":\d+,\\"name\\":\\"([^"\\]+)',
        html
    )

    valores = [quartos, suites, banheiros, garagens]
    valores = ["" if v == "null" else v for v in valores]

    if not preco or not (50000 <= int(preco) <= 30000000):
        return None

    areas = [area_util, area_total]

    for valor in areas:
        if valor:
            numero = int(valor)

            if numero < 20 or numero > 3000:
                return None

    if not area_util and not area_total:
        return None

    if not bairro:
        return None

    limites = [20, 15, 20, 30]

    for valor, limite in zip(valores, limites):
        if valor and int(valor) > limite:
            return None

    return {
        "preco": preco,
        "area_util": area_util,
        "area_total": area_total,
        "quartos": valores[0],
        "suites": valores[1],
        "banheiros": valores[2],
        "garagens": valores[3],
        "bairro": bairro,
        "link": link
    }


with open(ARQUIVO, "a", newline="", encoding="utf-8") as arquivo:
    escritor = csv.DictWriter(arquivo, fieldnames=CAMPOS)

    if arquivo.tell() == 0:
        escritor.writeheader()

    total = len(links_salvos)
    pagina = 1

    while total < LIMITE:
        print(f"Página {pagina} | Imóveis salvos: {total}")

        resposta = requests.get(
            URL + str(pagina),
            headers=headers,
            timeout=20
        )
        resposta.raise_for_status()

        soup = BeautifulSoup(resposta.text, "html.parser")
        links = set()

        for a in soup.find_all("a", href=True):
            href = a["href"]

            if "/imovel/casa-a-venda" in href:
                links.add(urljoin(BASE, href))

        if not links:
            print("Nenhum anúncio encontrado. Finalizando.")
            break

        novos = links - links_salvos

        for link in novos:
            if total >= LIMITE:
                break

            try:
                pagina_imovel = requests.get(
                    link,
                    headers=headers,
                    timeout=20
                )
                pagina_imovel.raise_for_status()

                imovel = extrair(pagina_imovel.text, link)

                if imovel:
                    escritor.writerow(imovel)
                    arquivo.flush()

                    links_salvos.add(link)
                    total += 1

                    if total % 20 == 0:
                        print(f"Imóveis válidos: {total}")

            except requests.RequestException:
                continue

            time.sleep(0.3)

        pagina += 1

print(f"\nColeta finalizada. Total válido: {total}")
