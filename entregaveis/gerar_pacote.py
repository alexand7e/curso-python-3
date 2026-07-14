# -*- coding: utf-8 -*-
"""
=====================================================================
 ENTREGAVEL - Modulo 2: gerar o "pacote" completo de uma vez
=====================================================================

A partir de uma planilha (CSV) do formulario de nivelamento, gera - com a
identidade visual do Estado do Piaui (brasao, marca d'agua e cores):

  1. saidas/planilha_turma.xlsx     -> planilha timbrada e formatada  (pandas + openpyxl)
  2. saidas/grafico_nivel.png       -> grafico do nivel da turma       (matplotlib)
  3. saidas/relatorio_turma.pdf     -> relatorio com capa e rodape     (reportlab + pypdf)
  4. saidas/declaracoes/*.docx      -> 1 declaracao (papel timbrado)   (python-docx)

Como rodar (com o .venv ativo):

    python entregaveis/gerar_pacote.py

O visual (cores, brasao, marca d'agua) fica em `estilo.py`. Procure os
comentarios "# COMPLETE AQUI": sao pontos para VOCE estender com a ajuda da IA.
"""
from __future__ import annotations

from datetime import date
from pathlib import Path

import matplotlib
matplotlib.use("Agg")  # backend sem janela - so salva a imagem em arquivo
import pandas as pd
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Cm, Pt, RGBColor
from openpyxl.drawing.image import Image as XLImage
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from pypdf import PdfWriter
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import (Image, KeepTogether, PageBreak, Paragraph,
                                SimpleDocTemplate, Spacer, Table, TableStyle)

import estilo  # identidade visual compartilhada (mesma pasta)

# --- caminhos (sempre relativos a raiz do projeto, nao ao terminal) -----------
RAIZ = Path(__file__).resolve().parent.parent
ENTRADA = RAIZ / "dados" / "nivelamento_anonimizado.csv"
SAIDAS = RAIZ / "saidas"
DECLARACOES = SAIDAS / "declaracoes"

EIXOS = {
    "exp_geral": "Experiencia geral",
    "exp_python": "Experiencia Python",
    "logica": "Logica de programacao",
    "planilhas": "Planilhas (Excel/Sheets)",
}


# =====================================================================
# 1) LER e LIMPAR os dados
# =====================================================================
def carregar_dados() -> pd.DataFrame:
    df = pd.read_csv(ENTRADA)
    for col in EIXOS:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    # COMPLETE AQUI: quer analisar so um setor/escola? filtre o df aqui.
    return df


# =====================================================================
# 2) PLANILHA timbrada (pandas escreve, openpyxl embeleza)
# =====================================================================
def gerar_planilha(df: pd.DataFrame) -> Path:
    destino = SAIDAS / "planilha_turma.xlsx"
    linha_cabecalho = 4  # a tabela comeca abaixo do timbre

    with pd.ExcelWriter(destino, engine="openpyxl") as writer:
        df.to_excel(writer, index=False, sheet_name="Turma", startrow=linha_cabecalho - 1)
        ws = writer.sheets["Turma"]
        n_col = df.shape[1]
        ultima = get_column_letter(n_col)

        # Timbre: brasao + titulo no topo.
        if estilo.BRASAO.exists():
            img = XLImage(str(estilo.BRASAO))
            img.height, img.width = 52, 45
            ws.add_image(img, "A1")
        ws.merge_cells(f"B1:{ultima}1")
        ws["B1"] = "Relatorio de Nivelamento da Turma"
        ws["B1"].font = Font(bold=True, size=15, color=estilo.AZUL_ESCURO[1:])
        ws.merge_cells(f"B2:{ultima}2")
        ws["B2"] = f"{estilo.ORGAO_LINHA2} - gerado em {date.today():%d/%m/%Y}"
        ws["B2"].font = Font(size=10, color=estilo.MUTED[1:])

        # Cabecalho da tabela.
        borda = Border(*[Side(style="thin", color="D9D9D9")] * 4)
        for celula in ws[linha_cabecalho]:
            celula.font = Font(bold=True, color="FFFFFF")
            celula.fill = PatternFill("solid", fgColor=estilo.AZUL_ESCURO[1:])
            celula.alignment = Alignment(vertical="center", wrap_text=True)
            celula.border = borda

        # Zebra nas linhas de dados.
        zebra = PatternFill("solid", fgColor=estilo.FAIXA_CLARA[1:])
        for i, linha in enumerate(ws.iter_rows(min_row=linha_cabecalho + 1,
                                               max_row=linha_cabecalho + len(df))):
            for celula in linha:
                celula.border = borda
                if i % 2 == 0:
                    celula.fill = zebra

        # Larguras, congelamento e filtro.
        for coluna in ws.iter_cols(min_row=linha_cabecalho, max_row=linha_cabecalho + len(df)):
            largura = max((len(str(c.value)) if c.value else 0) for c in coluna)
            ws.column_dimensions[coluna[0].column_letter].width = min(largura + 2, 45)
        ws.freeze_panes = f"A{linha_cabecalho + 1}"
        ws.auto_filter.ref = f"A{linha_cabecalho}:{ultima}{linha_cabecalho + len(df)}"

    print(f"  [1/4] Planilha  -> {destino.relative_to(RAIZ)}")
    return destino


# =====================================================================
# 3) GRAFICOS (delegados ao modulo de estilo)
# =====================================================================
def gerar_graficos(df: pd.DataFrame) -> tuple[Path, Path]:
    g1 = estilo.grafico_nivel_medio(df, SAIDAS / "grafico_nivel.png", EIXOS)
    g2 = estilo.grafico_distribuicao_python(df, SAIDAS / "grafico_python.png")
    # COMPLETE AQUI: crie um 3o grafico (ex.: temas de interesse) em estilo.py.
    print(f"  [2/4] Graficos  -> {g1.relative_to(RAIZ)}, {g2.relative_to(RAIZ)}")
    return g1, g2


# =====================================================================
# 4) RELATORIO em PDF - capa + conteudo (reportlab); junta com pypdf
# =====================================================================
def _resumo_interesses(df: pd.DataFrame, top: int = 5) -> list[tuple[str, int]]:
    contagem: dict[str, int] = {}
    for linha in df["temas_interesse"].dropna():
        for tema in str(linha).split(","):
            tema = tema.strip()
            if tema:
                contagem[tema] = contagem.get(tema, 0) + 1
    return sorted(contagem.items(), key=lambda x: x[1], reverse=True)[:top]


def _cartao_kpi(numero: str, rotulo: str, estilos) -> Table:
    st_num = ParagraphStyle("kpi_num", parent=estilos["Normal"], alignment=TA_CENTER,
                            fontName="Helvetica-Bold", fontSize=22,
                            textColor=colors.HexColor(estilo.AZUL_ESCURO), leading=24)
    st_rot = ParagraphStyle("kpi_rot", parent=estilos["Normal"], alignment=TA_CENTER,
                            fontSize=8.5, textColor=colors.HexColor(estilo.TINTA_SUAVE), leading=11)
    celula = [[Paragraph(numero, st_num)], [Paragraph(rotulo, st_rot)]]
    t = Table(celula, colWidths=[5.1 * cm])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor(estilo.FAIXA_CLARA)),
        ("BOX", (0, 0), (-1, -1), 0.5, colors.HexColor("#D6DEEC")),
        ("TOPPADDING", (0, 0), (-1, 0), 10),
        ("BOTTOMPADDING", (0, -1), (-1, -1), 8),
    ]))
    return t


def gerar_pdf(df: pd.DataFrame, grafico1: Path, grafico2: Path) -> Path:
    estilos = getSampleStyleSheet()
    azul = colors.HexColor(estilo.AZUL_ESCURO)
    tinta = colors.HexColor(estilo.TINTA)
    suave = colors.HexColor(estilo.TINTA_SUAVE)

    h_titulo = ParagraphStyle("h_titulo", parent=estilos["Title"], textColor=azul, fontSize=22)
    h_secao = ParagraphStyle("h_secao", parent=estilos["Heading2"], textColor=azul, fontSize=13)
    normal = ParagraphStyle("corpo", parent=estilos["Normal"], textColor=tinta, fontSize=10, leading=15)
    centro = ParagraphStyle("centro", parent=normal, alignment=TA_CENTER)
    orgao = ParagraphStyle("orgao", parent=centro, textColor=suave, fontSize=11, leading=15)

    destino = SAIDAS / "relatorio_turma.pdf"
    doc = SimpleDocTemplate(str(destino), pagesize=A4,
                            topMargin=3 * cm, bottomMargin=2.2 * cm,
                            leftMargin=2 * cm, rightMargin=2 * cm,
                            title="Relatorio de Nivelamento", author=estilo.ORGAO_LINHA2)

    els = []

    # ---------- CAPA ----------
    els.append(Spacer(1, 3 * cm))
    if estilo.BRASAO.exists():
        capa_brasao = Image(str(estilo.BRASAO), width=4.2 * cm, height=4.2 * cm * 1108 / 960)
        capa_brasao.hAlign = "CENTER"
        els.append(capa_brasao)
    els.append(Spacer(1, 0.8 * cm))
    els.append(Paragraph(estilo.ORGAO_LINHA1, orgao))
    els.append(Paragraph(estilo.ORGAO_LINHA2, orgao))
    els.append(Spacer(1, 1.4 * cm))
    els.append(Paragraph("Relatorio de Nivelamento da Turma", h_titulo))
    els.append(Spacer(1, 0.3 * cm))
    els.append(Paragraph("Modulo 2 - Automacao de Documentos com Python", centro))
    els.append(Spacer(1, 0.2 * cm))
    els.append(Paragraph(f"Teresina (PI), {estilo.data_por_extenso()}", centro))
    els.append(PageBreak())

    # ---------- CONTEUDO ----------
    els.append(Paragraph("Panorama da turma", h_secao))
    els.append(Spacer(1, 0.3 * cm))

    # Cartoes KPI (3 numeros de destaque).
    kpis = Table([[
        _cartao_kpi(str(len(df)), "PARTICIPANTES", estilos),
        _cartao_kpi(f"{df['exp_python'].mean():.1f}", "MEDIA - PYTHON (1 a 5)", estilos),
        _cartao_kpi(str(int((df["exp_python"] == 1).sum())), "INICIANTES EM PYTHON", estilos),
    ]], colWidths=[5.5 * cm] * 3)
    kpis.setStyle(TableStyle([("ALIGN", (0, 0), (-1, -1), "CENTER"),
                              ("LEFTPADDING", (0, 0), (-1, -1), 3),
                              ("RIGHTPADDING", (0, 0), (-1, -1), 3)]))
    els.append(kpis)
    els.append(Spacer(1, 0.7 * cm))

    els.append(Image(str(grafico1), width=15 * cm, height=15 * cm * 4.8 / 8.6))
    els.append(Spacer(1, 0.5 * cm))
    els.append(Image(str(grafico2), width=15 * cm, height=15 * cm * 4.2 / 8.6))
    els.append(Spacer(1, 0.6 * cm))

    # Top interesses como tabela zebrada (mantida junta, sem quebrar entre paginas).
    linhas = [["Tema", "Pessoas"]] + [[t, str(q)] for t, q in _resumo_interesses(df)]
    tab = Table(linhas, colWidths=[12 * cm, 3 * cm])
    tab.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), azul),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor(estilo.FAIXA_CLARA)]),
        ("LINEBELOW", (0, 0), (-1, -1), 0.4, colors.HexColor(estilo.GRADE)),
        ("ALIGN", (1, 0), (1, -1), "CENTER"),
        ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
    ]))
    els.append(KeepTogether([
        Paragraph("Temas de maior interesse", h_secao),
        Spacer(1, 0.2 * cm),
        tab,
    ]))
    # COMPLETE AQUI: adicione uma secao com as ideias de projeto (coluna ideia_projeto).

    # A capa nao leva cabecalho; as demais paginas levam brasao/rodape/marca d'agua.
    doc.build(els, onFirstPage=lambda c, d: None,
              onLaterPages=estilo.desenhar_marca_dagua_e_chrome)
    print(f"  [3/4] PDF       -> {destino.relative_to(RAIZ)}")
    return destino


# =====================================================================
# 5) DECLARACOES em Word - papel timbrado, uma por pessoa (python-docx)
# =====================================================================
def _timbre_word(doc: Document) -> None:
    """Cabecalho (papel timbrado): brasao centralizado + nome do orgao."""
    cab = doc.sections[0].header
    p_img = cab.paragraphs[0]
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    if estilo.BRASAO.exists():
        p_img.add_run().add_picture(str(estilo.BRASAO), height=Cm(2.0))
    p_txt = cab.add_paragraph()
    p_txt.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p_txt.add_run(f"{estilo.ORGAO_LINHA1}\n{estilo.ORGAO_LINHA2}")
    r.bold = True
    r.font.size = Pt(10)
    r.font.color.rgb = RGBColor(0x1c, 0x5c, 0xab)


def gerar_declaracoes(df: pd.DataFrame) -> int:
    DECLARACOES.mkdir(parents=True, exist_ok=True)
    for _, pessoa in df.iterrows():
        doc = Document()
        _timbre_word(doc)

        doc.add_paragraph()  # respiro apos o timbre
        titulo = doc.add_paragraph()
        titulo.alignment = WD_ALIGN_PARAGRAPH.CENTER
        rt = titulo.add_run("DECLARACAO DE PARTICIPACAO")
        rt.bold = True
        rt.font.size = Pt(14)

        doc.add_paragraph()
        corpo = doc.add_paragraph(
            f"Declaramos, para os devidos fins, que {pessoa['participante']} participou "
            f"do Modulo 2 - Automacao de Documentos com Python, com carga horaria de 8 horas, "
            f"demonstrando nivel previo em Python igual a {int(pessoa['exp_python'])} "
            f"(escala de 1 a 5) e prioridade declarada {int(pessoa['prioridade'])} para o curso."
        )
        corpo.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        corpo.paragraph_format.line_spacing = 1.5
        # COMPLETE AQUI: troque por um OFICIO/CERTIFICADO com o texto do seu setor.

        doc.add_paragraph()
        data = doc.add_paragraph(f"Teresina (PI), {estilo.data_por_extenso()}.")
        data.alignment = WD_ALIGN_PARAGRAPH.CENTER

        for _ in range(3):
            doc.add_paragraph()
        assin = doc.add_paragraph("_______________________________\nCoordenacao do Curso")
        assin.alignment = WD_ALIGN_PARAGRAPH.CENTER

        doc.save(DECLARACOES / f"declaracao_{pessoa['participante']}.docx")

    print(f"  [4/4] Word      -> {DECLARACOES.relative_to(RAIZ)}/ ({len(df)} arquivos)")
    return len(df)


# =====================================================================
# PIPELINE - roda tudo na ordem
# =====================================================================
def main() -> None:
    print("Gerando o pacote de documentos da turma (com identidade do Estado do Piaui)...\n")
    SAIDAS.mkdir(parents=True, exist_ok=True)

    df = carregar_dados()
    gerar_planilha(df)
    g1, g2 = gerar_graficos(df)
    gerar_pdf(df, g1, g2)
    gerar_declaracoes(df)

    print(f"\nPronto! Abra a pasta '{SAIDAS.relative_to(RAIZ)}' e confira os arquivos. :)")


if __name__ == "__main__":
    main()
