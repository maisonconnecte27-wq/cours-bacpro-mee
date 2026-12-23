---
name: build-pdf
description: Commande /build-pdf du projet cours-bacpro-mee.
---

# Commande : build-pdf

description: Compile un document de séquence en PDF A4 et contrôle la mise en page.
arguments:
  - name: sequence
    description: chemin vers le dossier de la séquence (ex: cours/seconde/sequence-01)
    required: true
  - name: engine
    description: moteur de compilation (typst, html-wkhtmltopdf, latex)
    required: false
body: |
  Tu vas compiler un document de séquence en PDF A4.

  PARAMÈTRES :
  - Séquence : {sequence} (chemin vers cours/<niveau>/sequence-XX/)
  - Moteur : {engine} (typst, html-wkhtmltopdf ou latex ; défaut : html-wkhtmltopdf)

  ACTIONS :
  1. Choisis le skill approprié selon le moteur :
     - typst   -> skill typst       (scripts/md_to_typst.py + build_pdf.py + typst.exe)
     - html-wkhtmltopdf -> skill html-wkhtmltopdf (scripts/md_to_html.py + html_to_pdf.py + wkhtmltopdf.exe)
     - latex   -> skill latex-miktex (pdflatex.exe via MiKTeX)
  2. Applique la charte A4 (skill charte-a4-mee) : marges 15 mm, police gratuite, 3 couleurs, en-tête (niveau, séquence, compétences), pied de page (n° page, date, établissement).
  3. Compile en PDF dans sortie_pdf/.
  4. Convertit chaque page en image avec pdftoppm (Poppler) pour inspection visuelle.
  5. Repère les débordements, pages vides, contrastes insuffisants en noir et blanc (skill mise-en-page-a4).
  6. Signale les anomalies avec numéro de page.

