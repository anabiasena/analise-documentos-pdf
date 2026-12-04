# Análise de Documentos PDF

Projeto em Python para extrair e analisar documentos PDF utilizando **PyMuPDF**, **pdfplumber** e **Pandas**.

## Funcionalidades

- Extração do texto de cada página com PyMuPDF.
- Contagem de páginas, palavras e caracteres por página.
- Identificação de palavras mais frequentes e palavras-chave (com remoção básica de stopwords em português e inglês).
- Extração de tabelas com pdfplumber.
- Organização dos resultados em DataFrames do Pandas.
- Exportação para CSV em UTF-8 com BOM (compatível com Excel).

## Estrutura

```text
analise-documentos-pdf/
├── data/
│   └── pdfs/                 # coloque aqui os PDFs a analisar
├── outputs/
│   ├── analise_documentos.csv
│   └── tabelas_extraidas.csv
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

# 4. Adicione PDFs em data/pdfs/

# 5. Execute a análise
python src/analisar_pdfs.py
```

Para personalizar pastas e quantidade de palavras frequentes:

```bash
python src/analisar_pdfs.py --entrada data/pdfs --saida outputs --top-n 15
```

## Arquivos gerados

### `outputs/analise_documentos.csv`
Uma linha por página, com nome do documento, total de páginas, número da página, contagem de palavras e caracteres, quantidade de tabelas, palavras frequentes, palavras-chave e texto extraído.

### `outputs/tabelas_extraidas.csv`
Uma linha por tabela identificada, contendo documento, página, número da tabela e os dados serializados em JSON.

## Observações e limitações

- PDFs digitalizados como imagem podem não conter camada textual. Para esses casos, será necessário adicionar OCR (por exemplo, Tesseract).
- A extração de tabelas depende da estrutura visual do PDF e pode exigir ajustes nas configurações do pdfplumber para documentos complexos.
- A lista de stopwords é básica e pode ser ampliada conforme o idioma e o domínio dos documentos.
- Os PDFs de exemplo que acompanham a entrega são documentos demonstrativos gerados para validar o fluxo. Substitua-os ou acrescente documentos públicos/originais para produzir a análise final dos PDFs reais solicitados na atividade.

## Tecnologias

- Python
- PyMuPDF
- pdfplumber
- Pandas
- ReportLab (somente para gerar os PDFs demonstrativos do projeto)
