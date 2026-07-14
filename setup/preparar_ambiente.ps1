# =====================================================================
#  Preparar ambiente - Modulo 2 (Windows / PowerShell)
#
#  O que faz, em ordem:
#    1. Confere se o Python esta instalado.
#    2. Cria o ambiente virtual .venv (se ainda nao existir).
#    3. Ativa o .venv.
#    4. Atualiza o pip e instala as bibliotecas do requirements.txt.
#    5. Roda o diagnostico (preparar_ambiente.py).
#
#  Como rodar (no terminal do VS Code, dentro da pasta do projeto):
#      .\setup\preparar_ambiente.ps1
#
#  Se der erro de permissao ("execution policy"), rode uma vez:
#      Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
#  e tente de novo. (Isso vale so para esta janela do terminal.)
# =====================================================================

$ErrorActionPreference = "Stop"

# Vai para a raiz do projeto (a pasta acima de \setup)
$raiz = Split-Path -Parent $PSScriptRoot
Set-Location $raiz
Write-Host ""
Write-Host "Pasta do projeto: $raiz" -ForegroundColor Cyan

# 1) Python instalado? -------------------------------------------------
Write-Host ""
Write-Host "[1/5] Procurando o Python..." -ForegroundColor Cyan
$py = $null
if (Get-Command py -ErrorAction SilentlyContinue)     { $py = "py -3" }
elseif (Get-Command python -ErrorAction SilentlyContinue) { $py = "python" }

if (-not $py) {
    Write-Host "  Python nao encontrado." -ForegroundColor Red
    Write-Host "  Baixe em https://www.python.org/downloads/ e marque 'Add Python to PATH'." -ForegroundColor Yellow
    exit 1
}
Write-Host "  Encontrado: $py" -ForegroundColor Green

# 2) Criar o .venv -----------------------------------------------------
Write-Host ""
Write-Host "[2/5] Ambiente virtual (.venv)..." -ForegroundColor Cyan
if (Test-Path ".venv") {
    Write-Host "  Ja existe. Reaproveitando." -ForegroundColor Green
} else {
    Write-Host "  Criando .venv (pode levar alguns segundos)..."
    Invoke-Expression "$py -m venv .venv"
    Write-Host "  Criado." -ForegroundColor Green
}

# 3) Ativar o .venv ----------------------------------------------------
Write-Host ""
Write-Host "[3/5] Ativando o .venv..." -ForegroundColor Cyan
& ".\.venv\Scripts\Activate.ps1"
Write-Host "  Ativado." -ForegroundColor Green

# 4) Instalar as bibliotecas ------------------------------------------
Write-Host ""
Write-Host "[4/5] Instalando as bibliotecas (requirements.txt)..." -ForegroundColor Cyan
python -m pip install --upgrade pip --quiet
python -m pip install -r requirements.txt
Write-Host "  Bibliotecas instaladas." -ForegroundColor Green

# 5) Diagnostico -------------------------------------------------------
Write-Host ""
Write-Host "[5/5] Rodando o diagnostico..." -ForegroundColor Cyan
python setup\preparar_ambiente.py

Write-Host ""
Write-Host "Pronto! No VS Code, confirme o interpretador do .venv" -ForegroundColor Cyan
Write-Host "(Ctrl+Shift+P > 'Python: Select Interpreter' > escolha o .venv)." -ForegroundColor Cyan
Write-Host "Depois abra notebooks\00_pensamento_computacional.ipynb e comece. :)" -ForegroundColor Cyan
