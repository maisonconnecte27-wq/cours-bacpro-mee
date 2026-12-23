#!/usr/bin/env pwsh
# tools/activate.ps1 - Ajoute au PATH les binaires de la chaîne d'outils cours-bacpro-mee.
# À exécuter dans chaque terminal PowerShell avant d'utiliser les outils :
#   & ./tools/activate.ps1

$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Definition
$projectRoot = Resolve-Path "$scriptDir\.."

$paths = @(
    # Java (requis par PlantUML)
    "C:\Program Files\Eclipse Adoptium\jdk-11.0.33.10001-hotspot\bin",
    # ImageMagick (magick)
    "C:\Program Files\ImageMagick-7.1.2-Q16-HDRI",
    # Outils locaux du projet
    "$projectRoot\tools"
)

foreach ($p in $paths) {
    if (Test-Path $p) {
        $env:PATH = "$p;" + $env:PATH
    }
}

Write-Host "Chaîne d'outils cours-bacpro-mee activée (PATH mis à jour pour cette session)."
Write-Host "Outils disponibles : typst, inkscape, dot, magick, pdftoppm, weasyprint, mmdc, svgo, java (+ plantuml.jar), python, node, npm."
