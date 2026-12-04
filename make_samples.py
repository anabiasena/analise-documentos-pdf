from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import cm
from pathlib import Path

out=Path('data/pdfs'); out.mkdir(parents=True,exist_ok=True)
styles=getSampleStyleSheet()

def build(path,title,paragraphs,table_data):
    story=[Paragraph(title,styles['Title']),Spacer(1,12)]
    for p in paragraphs:
        story.append(Paragraph(p,styles['BodyText'])); story.append(Spacer(1,10))
    story.append(Paragraph('Tabela de indicadores',styles['Heading2']))
    t=Table(table_data, repeatRows=1)
    t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#d9eaf7')),('GRID',(0,0),(-1,-1),0.5,colors.grey),('FONTNAME',(0,0),(-1,0),'Helvetica-Bold'),('PADDING',(0,0),(-1,-1),6)]))
    story.append(t)
    SimpleDocTemplate(str(path),pagesize=A4,rightMargin=2*cm,leftMargin=2*cm,topMargin=2*cm,bottomMargin=2*cm).build(story)

build(out/'relatorio_economico_demo.pdf','Relatório Econômico Demonstrativo',[
    'Este documento demonstrativo apresenta indicadores econômicos utilizados em exercícios de análise documental. O objetivo é testar a extração de texto, a contagem de palavras e a identificação de tabelas em arquivos PDF.',
    'A análise de dados permite organizar informações, comparar resultados e apoiar decisões. Indicadores como receita, investimento e emprego ajudam a compreender o desempenho de uma atividade econômica.',
    'Os valores apresentados nesta tabela são fictícios e foram criados exclusivamente para validar o funcionamento do programa. Não representam estatísticas oficiais nem resultados de uma instituição.'
],[['Indicador','2023','2024'],['Receita (R$ mil)','1250','1480'],['Investimento (R$ mil)','320','410'],['Empregos','85','97']])

build(out/'relatorio_gestao_demo.pdf','Relatório de Gestão Demonstrativo',[
    'O relatório de gestão reúne informações sobre planejamento, execução e monitoramento de atividades. A gestão orientada por dados utiliza indicadores para acompanhar metas, identificar desvios e propor melhorias.',
    'A qualidade da informação depende da clareza dos registros, da consistência das fontes e da análise crítica dos resultados. A automação da leitura de documentos pode reduzir tarefas manuais e facilitar a consolidação de dados.',
    'Este segundo documento também é um exemplo didático, criado para demonstrar o processamento de mais de um PDF e a geração de resultados separados por documento e página.'
],[['Área','Meta','Realizado'],['Financeiro','100','92'],['Operações','80','88'],['Pessoas','90','94']])
