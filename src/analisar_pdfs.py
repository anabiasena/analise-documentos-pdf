from __future__ import annotations

import argparse
import re
import json
import logging
from collections import Counter
from pathlib import Path
from typing import Any

import fitz  # PyMuPDF
import pandas as pd
import pdfplumber

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")

STOPWORDS = set("""
a o os as um uma uns umas de da do das dos em no na nos nas por para com sem sob sobre entre e ou mas que se ao aos à às é ser estar foi são sua seu suas seus como mais menos muito muita muitos muitas já também não sim isso isto aquele aquela aqueles aquelas este esta estes estas ele ela eles elas eu você vocês nós meu minha meus minhas nosso nossa seus suas the a an and or but if then else for to of in on at by from with without about as is are was were be been being this that these those it its their his her they them we you your our not no yes can could should would may might will shall have has had do does did document report annual financial statement information data table page
""".split())


def normalizar_palavras(texto: str) -> list[str]:
    palavras = re.findall(r"[A-Za-zÀ-ÖØ-öø-ÿ]{3,}", texto.lower())
    return [p for p in palavras if p not in STOPWORDS and not p.isdigit()]


def extrair_tabelas(caminho: Path) -> list[dict[str, Any]]:
    tabelas: list[dict[str, Any]] = []
    try:
        with pdfplumber.open(caminho) as pdf:
            for numero_pagina, pagina in enumerate(pdf.pages, start=1):
                for indice, tabela in enumerate(pagina.extract_tables() or [], start=1):
                    if not tabela:
                        continue
                    tabelas.append({
                        "documento": caminho.name,
                        "pagina": numero_pagina,
                        "tabela": indice,
                        "dados": json.dumps(tabela, ensure_ascii=False),
                    })
    except Exception as exc:
        logging.warning("Falha ao extrair tabelas de %s: %s", caminho.name, exc)
    return tabelas


def analisar_pdf(caminho: Path, top_n: int = 10) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    linhas: list[dict[str, Any]] = []
    tabelas = extrair_tabelas(caminho)
    try:
        documento = fitz.open(caminho)
    except Exception as exc:
        logging.error("Não foi possível abrir %s: %s", caminho.name, exc)
        return linhas, tabelas

    with documento:
        textos_documento = [pagina.get_text("text") or "" for pagina in documento]
        texto_completo = "\n".join(textos_documento)
        palavras_documento = normalizar_palavras(texto_completo)
        frequentes = Counter(palavras_documento).most_common(top_n)
        palavras_chave = ", ".join(p for p, _ in frequentes[:5])
        frequencia = ", ".join(f"{p}:{q}" for p, q in frequentes)
        tabelas_por_pagina = Counter(t["pagina"] for t in tabelas)

        for numero_pagina, texto in enumerate(textos_documento, start=1):
            palavras_pagina = normalizar_palavras(texto)
            linhas.append({
                "documento": caminho.name,
                "caminho_arquivo": str(caminho),
                "total_paginas_documento": len(documento),
                "pagina": numero_pagina,
                "palavras_pagina": len(re.findall(r"\b\w+\b", texto, flags=re.UNICODE)),
                "caracteres_pagina": len(texto),
                "palavras_validas_pagina": len(palavras_pagina),
                "tabelas_na_pagina": tabelas_por_pagina.get(numero_pagina, 0),
                "palavras_mais_frequentes_documento": frequencia,
                "palavras_chave_documento": palavras_chave,
                "texto_extraido": texto.strip(),
            })
    return linhas, tabelas


def main() -> None:
    parser = argparse.ArgumentParser(description="Extrai e analisa conteúdo de arquivos PDF.")
    parser.add_argument("--entrada", default="data/pdfs", help="Pasta com arquivos PDF")
    parser.add_argument("--saida", default="outputs", help="Pasta para os CSVs")
    parser.add_argument("--top-n", type=int, default=10, help="Quantidade de palavras frequentes")
    args = parser.parse_args()

    pasta_entrada = Path(args.entrada)
    pasta_saida = Path(args.saida)
    pasta_saida.mkdir(parents=True, exist_ok=True)
    arquivos = sorted(pasta_entrada.glob("*.pdf"))
    if not arquivos:
        raise SystemExit(f"Nenhum PDF encontrado em: {pasta_entrada.resolve()}")

    todas_linhas: list[dict[str, Any]] = []
    todas_tabelas: list[dict[str, Any]] = []
    for arquivo in arquivos:
        logging.info("Analisando %s", arquivo.name)
        linhas, tabelas = analisar_pdf(arquivo, args.top_n)
        todas_linhas.extend(linhas)
        todas_tabelas.extend(tabelas)

    df_paginas = pd.DataFrame(todas_linhas)
    df_paginas.to_csv(pasta_saida / "analise_documentos.csv", index=False, encoding="utf-8-sig")
    pd.DataFrame(todas_tabelas, columns=["documento", "pagina", "tabela", "dados"]).to_csv(
        pasta_saida / "tabelas_extraidas.csv", index=False, encoding="utf-8-sig"
    )
    logging.info("Concluído: %s páginas analisadas; %s tabelas extraídas.", len(df_paginas), len(todas_tabelas))
    logging.info("Arquivos salvos em %s", pasta_saida.resolve())


if __name__ == "__main__":
    main()
