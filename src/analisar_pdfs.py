from __future__ import annotations

import argparse
import json
import logging
import re
from collections import Counter
from pathlib import Path
from typing import Any

import pymupdf
import pandas as pd
import pdfplumber

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")

STOPWORDS = set("""
a o os as um uma uns umas de da do das dos em no na nos nas por para com sem sob sobre entre e ou mas que se ao aos à às é ser estar foi são sua seu suas seus como mais menos muito muita muitos muitas já também não sim isso isto aquele aquela aqueles aquelas este esta estes estas ele ela eles elas eu você vocês nós meu minha meus minhas nosso nossa the an and or but if then else for to of in on at by from with without about as is are was were be been being this that these those it its their his her they them we you your our not yes can could should would may might will shall have has had do does did document report annual financial statement information data table page
""".split())

COLUNAS_TABELAS = ["documento", "pagina", "tabela", "linhas", "colunas", "dados"]


def normalizar_palavras(texto: str) -> list[str]:
    palavras = re.findall(r"[A-Za-zÀ-ÖØ-öø-ÿ]{3,}", texto.lower())
    return [p for p in palavras if p not in STOPWORDS]


def tabela_e_relevante(tabela: list[list[Any]]) -> bool:
    """Evita salvar falsos positivos como rodapés e números de página."""
    linhas_validas = [
        [str(c).strip() if c is not None else "" for c in linha]
        for linha in tabela
        if linha and any(c is not None and str(c).strip() for c in linha)
    ]
    if len(linhas_validas) < 2:
        return False

    maior_numero_colunas = max(len(linha) for linha in linhas_validas)
    celulas_preenchidas = sum(bool(c) for linha in linhas_validas for c in linha)
    linhas_com_multiplas_colunas = sum(
        sum(bool(c) for c in linha) >= 2 for linha in linhas_validas
    )
    return (
        maior_numero_colunas >= 2
        and celulas_preenchidas >= 4
        and linhas_com_multiplas_colunas >= 2
    )


def extrair_tabelas(caminho: Path) -> list[dict[str, Any]]:
    tabelas_extraidas: list[dict[str, Any]] = []
    try:
        with pdfplumber.open(caminho) as pdf:
            for numero_pagina, pagina in enumerate(pdf.pages, start=1):
                tabelas_pagina = pagina.extract_tables() or []
                numero_tabela = 0
                for tabela in tabelas_pagina:
                    if not tabela or not tabela_e_relevante(tabela):
                        continue
                    numero_tabela += 1
                    tabelas_extraidas.append({
                        "documento": caminho.name,
                        "pagina": numero_pagina,
                        "tabela": numero_tabela,
                        "linhas": len(tabela),
                        "colunas": max(len(linha) for linha in tabela if linha),
                        "dados": json.dumps(tabela, ensure_ascii=False),
                    })
    except Exception as exc:
        logging.warning("Falha ao extrair tabelas de %s: %s", caminho.name, exc)
    return tabelas_extraidas


def analisar_pdf(
    caminho: Path, top_n: int = 10
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], dict[str, Any]]:
    linhas: list[dict[str, Any]] = []
    tabelas = extrair_tabelas(caminho)

    try:
        documento = pymupdf.open(caminho)
    except Exception as exc:
        logging.error("Não foi possível abrir %s: %s", caminho.name, exc)
        return linhas, tabelas, {
            "documento": caminho.name,
            "status": f"erro ao abrir: {exc}",
            "total_paginas": 0,
            "paginas_com_texto": 0,
            "paginas_sem_texto": 0,
            "total_palavras": 0,
            "total_caracteres": 0,
            "total_tabelas": len(tabelas),
            "palavras_chave": "",
        }

    with documento:
        textos_documento = [pagina.get_text("text") or "" for pagina in documento]
        texto_completo = "\n".join(textos_documento)
        palavras_documento = normalizar_palavras(texto_completo)
        frequentes = Counter(palavras_documento).most_common(top_n)
        palavras_chave = ", ".join(p for p, _ in frequentes[:5])
        frequencia = ", ".join(f"{p}:{q}" for p, q in frequentes)
        tabelas_por_pagina = Counter(t["pagina"] for t in tabelas)
        paginas_com_texto = sum(bool(texto.strip()) for texto in textos_documento)
        paginas_sem_texto = len(textos_documento) - paginas_com_texto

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

        resumo = {
            "documento": caminho.name,
            "status": "analisado",
            "total_paginas": len(documento),
            "paginas_com_texto": paginas_com_texto,
            "paginas_sem_texto": paginas_sem_texto,
            "total_palavras": sum(
                len(re.findall(r"\b\w+\b", texto, flags=re.UNICODE))
                for texto in textos_documento
            ),
            "total_caracteres": sum(len(texto) for texto in textos_documento),
            "total_tabelas": len(tabelas),
            "palavras_chave": palavras_chave,
        }

        if paginas_sem_texto:
            logging.warning(
                "%s: %s página(s) sem texto extraível; pode ser necessário OCR.",
                caminho.name,
                paginas_sem_texto,
            )

    return linhas, tabelas, resumo


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Extrai e analisa conteúdo de arquivos PDF."
    )
    parser.add_argument("--entrada", default="data/pdfs", help="Pasta com arquivos PDF")
    parser.add_argument("--saida", default="outputs", help="Pasta para os CSVs")
    parser.add_argument("--top-n", type=int, default=10, help="Quantidade de palavras frequentes")
    args = parser.parse_args()

    if args.top_n < 1:
        parser.error("--top-n deve ser um número maior que zero.")

    pasta_entrada = Path(args.entrada)
    pasta_saida = Path(args.saida)
    pasta_saida.mkdir(parents=True, exist_ok=True)

    if not pasta_entrada.exists():
        raise SystemExit(f"Pasta de entrada não encontrada: {pasta_entrada.resolve()}")

    arquivos = sorted(
        arquivo for arquivo in pasta_entrada.glob("*.pdf") if arquivo.is_file()
    )
    if not arquivos:
        raise SystemExit(f"Nenhum PDF encontrado em: {pasta_entrada.resolve()}")

    todas_linhas: list[dict[str, Any]] = []
    todas_tabelas: list[dict[str, Any]] = []
    todos_resumos: list[dict[str, Any]] = []

    for arquivo in arquivos:
        logging.info("Analisando %s", arquivo.name)
        linhas, tabelas, resumo = analisar_pdf(arquivo, args.top_n)
        todas_linhas.extend(linhas)
        todas_tabelas.extend(tabelas)
        todos_resumos.append(resumo)

    pd.DataFrame(todas_linhas).to_csv(
        pasta_saida / "analise_documentos.csv",
        index=False,
        encoding="utf-8-sig",
    )
    pd.DataFrame(todas_tabelas, columns=COLUNAS_TABELAS).to_csv(
        pasta_saida / "tabelas_extraidas.csv",
        index=False,
        encoding="utf-8-sig",
    )
    pd.DataFrame(todos_resumos).to_csv(
        pasta_saida / "resumo_documentos.csv",
        index=False,
        encoding="utf-8-sig",
    )

    total_paginas = sum(item["total_paginas"] for item in todos_resumos)
    total_tabelas = sum(item["total_tabelas"] for item in todos_resumos)
    logging.info(
        "Concluído: %s documento(s), %s página(s) e %s tabela(s) extraída(s).",
        len(arquivos),
        total_paginas,
        total_tabelas,
    )
    logging.info("Resultados salvos em %s", pasta_saida.resolve())


if __name__ == "__main__":
    main()
