# -*- coding: utf-8 -*-
"""
Identidade visual do Modulo 2 - reaproveitada pelo script e pelos notebooks.

Aqui ficam, num lugar so:
  - a PALETA de cores (institucional, validada para daltonismo);
  - o estilo dos GRAFICOS do matplotlib (limpo e com rotulos);
  - o BRASAO e a MARCA D'AGUA do Estado do Piaui;
  - o cabecalho, o rodape e a marca d'agua das paginas do PDF.

Assim, mudar uma cor em um lugar muda em todos os documentos.
"""
from __future__ import annotations

from pathlib import Path

# --- Paleta (hex validado - azul/agua institucional + tons de tinta) ----------
AZUL = "#256abf"          # cor principal dos graficos (magnitude)
AZUL_ESCURO = "#1c5cab"   # faixas e cabecalhos dos documentos
AGUA = "#1baf7a"          # segunda serie / destaque
TINTA = "#0b0b0b"         # texto principal
TINTA_SUAVE = "#52514e"   # texto secundario
MUTED = "#898781"         # eixos e rotulos discretos
GRADE = "#e1e0d9"         # linhas de grade (hairline)
BASE = "#c3c2b7"          # linha de base / eixo
SUPERFICIE = "#fcfcfb"    # fundo do grafico
FAIXA_CLARA = "#EDF1F9"   # zebra das tabelas/planilha

# --- Caminhos dos ativos ------------------------------------------------------
RAIZ = Path(__file__).resolve().parent.parent
ASSETS = RAIZ / "assets"
BRASAO = ASSETS / "brasao.png"
MARCA_DAGUA = ASSETS / "marca_dagua.png"

ORGAO_LINHA1 = "GOVERNO DO ESTADO DO PIAUI"
ORGAO_LINHA2 = "SECRETARIA DE ESTADO DA EDUCACAO"

# --- data por extenso em portugues (sem depender de locale do sistema) --------
_MESES = ["janeiro", "fevereiro", "marco", "abril", "maio", "junho", "julho",
          "agosto", "setembro", "outubro", "novembro", "dezembro"]


def data_por_extenso(d=None) -> str:
    from datetime import date
    d = d or date.today()
    return f"{d.day} de {_MESES[d.month - 1]} de {d.year}"


# =====================================================================
# GRAFICOS - matplotlib
# =====================================================================
def aplicar_estilo_matplotlib() -> None:
    """Deixa TODOS os graficos com o mesmo visual limpo. Chame uma vez."""
    import matplotlib as mpl
    mpl.rcParams.update({
        "figure.facecolor": SUPERFICIE,
        "axes.facecolor": SUPERFICIE,
        "axes.edgecolor": BASE,
        "axes.linewidth": 1.0,
        "axes.grid": True,
        "axes.grid.axis": "y",
        "grid.color": GRADE,
        "grid.linewidth": 0.9,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.spines.left": False,
        "axes.titlesize": 15,
        "axes.titleweight": "bold",
        "axes.titlecolor": TINTA,
        "axes.labelcolor": TINTA_SUAVE,
        "xtick.color": MUTED,
        "ytick.color": MUTED,
        "font.size": 11,
        "axes.axisbelow": True,
    })


def _finalizar_eixo(ax, titulo: str, subtitulo: str | None = None) -> None:
    ax.set_title(titulo, pad=18, loc="left")
    if subtitulo:
        ax.text(0.0, 1.02, subtitulo, transform=ax.transAxes,
                fontsize=10.5, color=MUTED, ha="left", va="bottom")
    ax.tick_params(length=0)  # tira os tracinhos dos eixos


def grafico_nivel_medio(df, destino: Path, areas: dict) -> Path:
    """Barras: nivel medio da turma por area (uma serie, rotulo em cada barra)."""
    import matplotlib.pyplot as plt
    aplicar_estilo_matplotlib()

    medias = [df[col].mean() for col in areas]
    rotulos = list(areas.values())

    fig, ax = plt.subplots(figsize=(8.6, 4.8), dpi=150)
    barras = ax.bar(rotulos, medias, color=AZUL, width=0.62, zorder=3)
    ax.set_ylim(0, 5)
    ax.set_yticks(range(0, 6))
    ax.set_ylabel("Nivel medio (1 a 5)")
    ax.bar_label(barras, fmt="%.1f", padding=4, fontsize=12,
                 fontweight="bold", color=TINTA)
    _finalizar_eixo(ax, "Nivel medio da turma por area",
                    f"Base: {len(df)} participantes - escala de 1 (iniciante) a 5 (avancado)")
    fig.tight_layout()
    fig.savefig(destino, dpi=150, bbox_inches="tight", facecolor=SUPERFICIE)
    plt.close(fig)
    return destino


def grafico_distribuicao_python(df, destino: Path) -> Path:
    """Barras: quantas pessoas em cada nivel de Python (1 a 5)."""
    import matplotlib.pyplot as plt
    aplicar_estilo_matplotlib()

    contagem = df["exp_python"].value_counts().reindex(range(1, 6), fill_value=0)

    fig, ax = plt.subplots(figsize=(8.6, 4.2), dpi=150)
    barras = ax.bar([str(i) for i in contagem.index], contagem.values,
                    color=AGUA, width=0.62, zorder=3)
    ax.set_ylabel("Pessoas")
    ax.set_xlabel("Nivel de experiencia com Python")
    ax.bar_label(barras, padding=4, fontsize=12, fontweight="bold", color=TINTA)
    ax.margins(y=0.18)
    _finalizar_eixo(ax, "Como a turma se distribui em Python",
                    "A maioria comeca do zero - por isso o curso parte do problema, nao do codigo")
    fig.tight_layout()
    fig.savefig(destino, dpi=150, bbox_inches="tight", facecolor=SUPERFICIE)
    plt.close(fig)
    return destino


# =====================================================================
# PDF - cabecalho, rodape e marca d'agua (reportlab)
# =====================================================================
def desenhar_marca_dagua_e_chrome(canvas, doc) -> None:
    """
    Callback do reportlab chamado em CADA pagina de conteudo:
    desenha a marca d'agua ao fundo, um cabecalho com o brasao e um rodape.
    Use em onPage / onLaterPages.
    """
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.units import cm
    from reportlab.lib import colors

    largura, altura = A4
    canvas.saveState()

    # --- marca d'agua centralizada (brasao esmaecido) ---
    if MARCA_DAGUA.exists():
        w = 12 * cm
        h = w * 1108 / 960
        canvas.drawImage(str(MARCA_DAGUA), (largura - w) / 2, (altura - h) / 2,
                         width=w, height=h, mask="auto", preserveAspectRatio=True)

    # --- cabecalho: brasao pequeno + nome do orgao + linha de acento ---
    if BRASAO.exists():
        bh = 1.5 * cm
        bw = bh * 960 / 1108
        canvas.drawImage(str(BRASAO), 2 * cm, altura - 2.4 * cm,
                         width=bw, height=bh, mask="auto", preserveAspectRatio=True)
    canvas.setFillColor(colors.HexColor(TINTA_SUAVE))
    canvas.setFont("Helvetica-Bold", 8.5)
    canvas.drawString(2 * cm + 1.4 * cm, altura - 1.55 * cm, ORGAO_LINHA1)
    canvas.setFont("Helvetica", 8)
    canvas.drawString(2 * cm + 1.4 * cm, altura - 1.95 * cm, ORGAO_LINHA2)
    canvas.setStrokeColor(colors.HexColor(AZUL_ESCURO))
    canvas.setLineWidth(1.4)
    canvas.line(2 * cm, altura - 2.6 * cm, largura - 2 * cm, altura - 2.6 * cm)

    # --- rodape: linha + texto + numero da pagina ---
    canvas.setStrokeColor(colors.HexColor(GRADE))
    canvas.setLineWidth(0.8)
    canvas.line(2 * cm, 1.6 * cm, largura - 2 * cm, 1.6 * cm)
    canvas.setFillColor(colors.HexColor(MUTED))
    canvas.setFont("Helvetica", 7.5)
    canvas.drawString(2 * cm, 1.2 * cm, "Modulo 2 - Automacao de Documentos com Python")
    canvas.drawRightString(largura - 2 * cm, 1.2 * cm, f"Pagina {doc.page}")
    canvas.restoreState()
