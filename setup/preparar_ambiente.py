# -*- coding: utf-8 -*-
"""
Diagnostico do ambiente do Modulo 2.

Este script usa SOMENTE a biblioteca padrao do Python, de proposito: ele precisa
funcionar ANTES de qualquer coisa estar instalada, para te dizer o que falta.

Rode assim (dentro da pasta do projeto):

    python setup\\preparar_ambiente.py        (Windows)
    python3 setup/preparar_ambiente.py        (Linux/Mac)

Ele confere, com ✔ / ✖:
  - a versao do Python;
  - se voce esta dentro do ambiente virtual (.venv);
  - quais bibliotecas do requirements.txt estao instaladas ou faltando;
  - se o VS Code esta apontado para o .venv.
E, quando algo falta, mostra o comando exato para resolver.
"""
from __future__ import annotations

import os
import sys
from importlib import metadata
from pathlib import Path

# --- deixa acentos e simbolos aparecerem certo no terminal do Windows ---------
try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

PYTHON_MINIMO = (3, 10)

# Bibliotecas que o modulo usa. Chave = nome no pip; valor = nome do "pacote de
# distribuicao" para consultar a versao instalada (quase sempre igual ao do pip).
BIBLIOTECAS = {
    "pandas": "pandas",
    "openpyxl": "openpyxl",
    "matplotlib": "matplotlib",
    "reportlab": "reportlab",
    "pypdf": "pypdf",
    "python-docx": "python-docx",  # importado como "docx", mas instalado como python-docx
    "pillow": "pillow",            # imagens (brasao, marca d'agua)
    "jupyter": "jupyter",
    "ipykernel": "ipykernel",
}

# --- simbolos e cores (com fallback para terminais sem suporte) ---------------
OK = "[ OK ]"
FALTA = "[FALTA]"
AVISO = "[AVISO]"
try:
    "✔".encode(sys.stdout.encoding or "utf-8")
    OK, FALTA, AVISO = "✔", "✖", "!"
except Exception:
    pass

RAIZ = Path(__file__).resolve().parent.parent


def titulo(texto: str) -> None:
    print("\n" + texto)
    print("-" * len(texto))


def checar_python() -> bool:
    titulo("1) Versao do Python")
    v = sys.version_info
    versao = f"{v.major}.{v.minor}.{v.micro}"
    if (v.major, v.minor) >= PYTHON_MINIMO:
        print(f"  {OK} Python {versao}")
        return True
    print(f"  {FALTA} Python {versao} - este curso pede {PYTHON_MINIMO[0]}.{PYTHON_MINIMO[1]} ou mais novo.")
    print("     Baixe em https://www.python.org/downloads/  (marque 'Add Python to PATH').")
    return False


def checar_venv() -> bool:
    titulo("2) Ambiente virtual (.venv)")
    dentro = sys.prefix != sys.base_prefix
    if dentro:
        print(f"  {OK} Voce esta rodando dentro de um ambiente virtual.")
        print(f"     ({sys.prefix})")
        return True
    print(f"  {AVISO} Voce esta usando o Python GLOBAL, nao o do projeto.")
    if (RAIZ / ".venv").exists():
        print("     O .venv existe, mas nao esta ativado. Ative com:")
        print("        Windows:  .\\.venv\\Scripts\\Activate.ps1")
        print("        Linux/Mac: source .venv/bin/activate")
    else:
        print("     O .venv ainda nao existe. Crie e ative com:")
        print("        Windows:  py -3 -m venv .venv ; .\\.venv\\Scripts\\Activate.ps1")
        print("        Linux/Mac: python3 -m venv .venv && source .venv/bin/activate")
    return False


def checar_bibliotecas() -> list[str]:
    titulo("3) Bibliotecas do curso")
    faltando = []
    for nome_pip, nome_dist in BIBLIOTECAS.items():
        try:
            versao = metadata.version(nome_dist)
            print(f"  {OK} {nome_pip:<14} {versao}")
        except metadata.PackageNotFoundError:
            print(f"  {FALTA} {nome_pip:<14} (nao instalada)")
            faltando.append(nome_pip)
    return faltando


def checar_vscode() -> None:
    titulo("4) VS Code apontando para o .venv (opcional)")
    settings = RAIZ / ".vscode" / "settings.json"
    if settings.exists() and ".venv" in settings.read_text(encoding="utf-8", errors="ignore"):
        print(f"  {OK} .vscode/settings.json ja aponta para o .venv.")
        print("     No VS Code, confirme no canto inferior direito se o interpretador")
        print("     selecionado e o do .venv (senao: Ctrl+Shift+P > 'Python: Select Interpreter').")
    else:
        print(f"  {AVISO} Nao encontrei a configuracao do VS Code. Isso e opcional,")
        print("     mas ajuda: selecione o interpretador do .venv em 'Python: Select Interpreter'.")


def main() -> int:
    print("=" * 60)
    print(" Diagnostico do ambiente - Modulo 2 (Automacao de Documentos)")
    print("=" * 60)

    py_ok = checar_python()
    venv_ok = checar_venv()
    faltando = checar_bibliotecas()
    checar_vscode()

    titulo("Resumo")
    if py_ok and not faltando:
        print(f"  {OK} Tudo pronto! Pode abrir o notebook 00 e comecar. Bom curso! :)")
        if not venv_ok:
            print(f"  {AVISO} (Dica: rode dentro do .venv para manter tudo organizado.)")
        return 0

    print(f"  {FALTA} Ainda falta um passo:")
    if not py_ok:
        print("     - Instale/atualize o Python (veja o item 1 acima).")
    if faltando:
        print("     - Instale as bibliotecas que faltam. O jeito mais simples:")
        print("          pip install -r requirements.txt")
        print("       (ou so as que faltam: pip install " + " ".join(faltando) + ")")
    print("\n  Depois de corrigir, rode este diagnostico de novo. Voce consegue!")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
