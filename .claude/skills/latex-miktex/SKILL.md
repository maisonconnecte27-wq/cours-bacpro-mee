# Skill : latex-miktex

description: Compile un document LaTeX en PDF A4 via MiKTeX (pdflatex) pour le projet cours-bacpro-mee.
mode: subagent

## Objet

Compiler un document .tex en PDF A4, respectant la charte graphique du projet (marges 15 mm, 3 couleurs, en-tête/pied de page, zéro invention technique).

## Outils et chemins

- **MiKTeX** : v25.12 (installé via winget)
- **pdflatex** : `C:\Users\steph\AppData\Local\Programs\MiKTeX\miktex\bin\x64\pdflatex.exe`
- MiKTeX n'est pas dans le PATH : toujours indiquer le chemin complet de pdflatex.exe.

## Procédure de compilation

```cmd
# Compiler un fichier .tex en PDF
"C:\Users\steph\AppData\Local\Programs\MiKTeX\miktex\bin\x64\pdflatex.exe" fichier.tex
```

## Règles obligatoires

1. **Format A4, marges 15 mm** sur tous les côtés (via `\usepackage[a4paper,margin=15mm]{geometry}`).
2. **Police gratuite et lisible** (DejaVu Sans ou Liberation Sans).
3. **Palette : 3 couleurs maximum**, cohérentes sur tous les documents.
4. **En-tête** : niveau, séquence, compétences visées (via `fancyhdr`).
5. **Pied de page** : numéro de page, date, nom de l'établissement (via `fancyhdr`).
6. **Lisible en noir et blanc** (contrastes suffisants sans compter sur la couleur).
7. **Zéro invention technique** : toute valeur technique non sourcée est marquée "À VÉRIFIER".
8. **pdflatex n'est pas dans le PATH** : toujours indiquer le chemin complet.

## Sortie

Les fichiers PDF sont générés localement (non commités sur Git, fichiers de build locaux).

## Note

Aucun script de conversion Markdown → LaTeX n'existe actuellement dans le projet. La chaîne opérationnelle pour le Markdown est HTML + wkhtmltopdf. LaTeX est disponible pour des documents .tex natifs ou pour une chaîne future.
