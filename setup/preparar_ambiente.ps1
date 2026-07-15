# =====================================================================
#  Preparar ambiente - Modulo 3 (Windows / PowerShell)
#
#  O que faz, em ordem:
#    1. Confere se o Python esta instalado (acha o executavel).
#    2. Cria o ambiente virtual .venv (se ainda nao existir).
#    3. Ativa o .venv e atualiza o pip.
#    4. Instala as bibliotecas do requirements.txt.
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

# --- Vai para a raiz do projeto -------------------------------------------
$raiz = Split-Path -Parent $PSScriptRoot
Set-Location $raiz
Write-Host ""
Write-Host "Pasta do projeto: $raiz" -ForegroundColor Cyan

# --- 1) Python instalado? -------------------------------------------------
Write-Host ""
Write-Host "[1/5] Procurando o Python..." -ForegroundColor Cyan

# Primeiro tenta py (launcher), depois python.exe
$pyExe = (Get-Command py -ErrorAction SilentlyContinue).Source
if (-not $pyExe) {
    $pyExe = (Get-Command python -ErrorAction SilentlyContinue).Source
}

if (-not $pyExe) {
    Write-Host "  Python nao encontrado." -ForegroundColor Red
    Write-Host "  Baixe em https://www.python.org/downloads/ e marque 'Add Python to PATH'." -ForegroundColor Yellow
    exit 1
}
Write-Host "  Encontrado: $pyExe" -ForegroundColor Green

# --- 2) Criar o .venv -----------------------------------------------------
Write-Host ""
Write-Host "[2/5] Ambiente virtual (.venv)..." -ForegroundColor Cyan
if (Test-Path ".venv") {
    Write-Host "  Ja existe. Reaproveitando." -ForegroundColor Green
} else {
    Write-Host "  Criando .venv (pode levar alguns segundos)..."
    & $pyExe -m venv .venv
    if ($LASTEXITCODE -ne 0) {
        Write-Host "  Erro ao criar .venv." -ForegroundColor Red
        exit 1
    }
    Write-Host "  Criado." -ForegroundColor Green
}

# --- 3) Ativar o .venv ----------------------------------------------------
Write-Host ""
Write-Host "[3/5] Ativando o .venv..." -ForegroundColor Cyan
$venvActivate = Join-Path $raiz ".venv\Scripts\Activate.ps1"
if (-not (Test-Path $venvActivate)) {
    Write-Host "  Erro: $venvActivate nao encontrado." -ForegroundColor Red
    exit 1
}
. $venvActivate
Write-Host "  Ativado: $env:VIRTUAL_ENV" -ForegroundColor Green
Write-Host "  Python:  $(python -c 'import sys; print(sys.executable)')" -ForegroundColor Gray

# --- 4) Instalar as bibliotecas ------------------------------------------
Write-Host ""
Write-Host "[4/5] Instalando as bibliotecas (requirements.txt)..." -ForegroundColor Cyan
python -m pip install --upgrade pip --quiet
python -m pip install -r requirements.txt
if ($LASTEXITCODE -ne 0) {
    Write-Host "  Erro ao instalar bibliotecas." -ForegroundColor Red
    exit 1
}
Write-Host "  Bibliotecas instaladas." -ForegroundColor Green

# --- 5) Diagnostico -------------------------------------------------------
Write-Host ""
Write-Host "[5/5] Rodando o diagnostico..." -ForegroundColor Cyan
python setup\preparar_ambiente.py

Write-Host ""
Write-Host "Pronto! No VS Code, confirme o interpretador do .venv" -ForegroundColor Cyan
Write-Host "(Ctrl+Shift+P > 'Python: Select Interpreter' > escolha o .venv)." -ForegroundColor Cyan
Write-Host "Depois abra notebooks\nb_etl.ipynb e comece. :)" -ForegroundColor Cyan
