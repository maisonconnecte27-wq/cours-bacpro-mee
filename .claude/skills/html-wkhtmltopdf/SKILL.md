# Skill : html-wkhtmltopdf

description: Génère un PDF A4 à partir de Markdown via HTML + CSS et wkhtmltopdf pour le projet cours-bacpro-mee.
mode: subagent

## Objet

Convertir le contenu Markdown d'une séquence Bac Pro MEIE en PDF A4 avec une charte graphique soignée (couleurs, tableaux stylisés, encadrés, en-tête/pied de page) via wkhtmltopdf.

## Outils et chemins

- **wkhtmltopdf** : v0.12.6-1 (installé via winget)
- Chemin : `C:\Program Files\wkhtmltopdf\bin\wkhtmltopdf.exe`
- **Scripts** :
  - `scripts/md_to_html.py` : Markdown → HTML (CSS intégré en inline, charte graphique)
  - `scripts/html_to_pdf.py` : HTML → PDF via wkhtmltopdf (A4, marges 15 mm, en-tête/pied de page)
- **Templates** :
  - `templates/html/template.html` : template HTML avec emplacement {TITRE} et {CONTENU}
  - `templates/html/style.css` : charte graphique (3 couleurs, A4, marges 15 mm)

## Procédure de génération

```cmd
# 1. Convertir le Markdown en HTML (CSS intégré)
python scripts/md_to_html.py cours/terminale/sequence-02

# 2. Convertir le HTML en PDF via wkhtmltopdf
python scripts/html_to_pdf.py sortie_html/terminale/sequence-02
```

## Règles obligatoires

1. **Format A4, marges 15 mm** sur tous les côtés.
2. **Police gratuite et lisible** (DejaVu Sans ou Liberation Sans).
3. **Palette : 3 couleurs maximum** (bleu #1F4E79, vert #2E7D32, orange #E8A13D).
4. **En-tête** : niveau, séquence, compétences visées (sur chaque page).
5. **Pied de page** : numéro de page, date, nom de l'établissement (sur chaque page).
6. **Lisible en noir et blanc** (contrastes suffisants).
7. **Zéro invention technique** : toute valeur technique non sourcée est marquée "À VÉRIFIER".
8. **CSS intégré en inline** dans chaque fichier HTML (requis par wkhtmltopdf qui ne résout pas les chemins relatifs).

## Sortie

- Fichiers HTML : `sortie_html/terminale/sequence-02/`
- Fichiers PDF : `sortie_pdf/terminale/sequence-02/` (non commités sur Git)

## Note

WeasyPrint est installé mais cassé sur Windows (DLL `libgobject-2.0-0` manquante). Chrome n'est pas disponible en ligne de commande. wkhtmltopdf est la chaîne opérationnelle.
