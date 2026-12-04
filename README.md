# Análise de Documentos PDF

Projeto em Python para extrair, organizar e analisar informações de documentos PDF utilizando **PyMuPDF**, **pdfplumber** e **Pandas**.

## Funcionalidades

- Extração de texto página a página com PyMuPDF.
- Contagem de páginas, palavras e caracteres.
- Identificação de palavras mais frequentes e palavras-chave, com remoção básica de stopwords em português e inglês.
- Extração de tabelas com pdfplumber, com filtros básicos para reduzir falsos positivos como rodapés e números de página.
- Contagem de tabelas por documento e por página.
- Identificação de páginas sem texto extraível, que podem precisar de OCR.
- Geração de três arquivos CSV em UTF-8 com BOM, compatíveis com Excel.

## Estrutura

```text
analise-documentos-pdf/
├── data/
│   └── pdfs/                 # PDFs de entrada
├── outputs/
│   ├── analise_documentos.csv
│   ├── tabelas_extraidas.csv
│   └── resumo_documentos.csv
├── src/
│   └── analisar_pdfs.py
├── requirements.txt
└── README.md
```

## Como executar

Recomendado: Python 3.10 ou superior.

```bash
# 1. Clone o repositório
git clone https://github.com/anabiasena/analise-documentos-pdf.git
cd analise-documentos-pdf

# 2. Crie e ative um ambiente virtual
python -m venv .venv
source .venv/bin/activate       # macOS/Linux
# .venv\\Scripts\\activate    # Windows

# 3. Instale as dependências
pip install -r requirements.txt

# 4. Coloque os PDFs na pasta data/pdfs/

# 5. Execute a análise
python src/analisar_pdfs.py
```

Para personalizar as pastas e a quantidade de palavras frequentes:

```bash
python src/analisar_pdfs.py --entrada data/pdfs --saida outputs --top-n 15
```

## Arquivos gerados

### `outputs/analise_documentos.csv`
Uma linha por página, com nome e caminho do documento, total de páginas, número da página, contagem de palavras e caracteres, quantidade de tabelas, palavras frequentes, palavras-chave e texto extraído.

### `outputs/tabelas_extraidas.csv`
Uma linha por tabela considerada relevante, com documento, página, número da tabela, quantidade de linhas e colunas e os dados serializados em JSON. Os filtros reduzem falsos positivos, mas a extração ainda deve ser conferida visualmente em documentos complexos.

### `outputs/resumo_documentos.csv`
Uma linha por PDF, com status da análise, total de páginas, páginas com e sem texto extraível, total de palavras, caracteres, tabelas e palavras-chave.

## Observações e limitações

- PDFs digitalizados como imagem podem não conter camada textual. O programa sinaliza páginas sem texto extraível, mas ainda não executa OCR. Para isso, será necessário integrar uma ferramenta como Tesseract.
- A extração de tabelas depende da estrutura visual do PDF. Os filtros ajudam a reduzir falsos positivos, mas não garantem que toda tabela seja identificada corretamente.
- A lista de stopwords é básica e pode ser ampliada conforme o idioma e o domínio dos documentos.
- Sempre confira uma amostra dos resultados com o PDF original antes de usar os dados em uma análise ou relatório.

## Tecnologias

- Python
- PyMuPDF
- pdfplumber
- Pandas
- ReportLab (utilizado para gerar PDFs demonstrativos)
