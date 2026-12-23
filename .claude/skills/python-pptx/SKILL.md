# Skill : python-pptx

description: Génère une présentation PowerPoint (.pptx) à partir de Markdown via python-pptx pour le projet cours-bacpro-mee.
mode: subagent

## Objet

Convertir le contenu Markdown d'une séquence Bac Pro MEIE en présentation PowerPoint (.pptx) avec diapositives de titre, sections, contenu, tableaux simplifiés et pied de page.

## Outils et chemins

- **python-pptx** : v1.0.2 (installé via pip)
- **Script** : `scripts/md_to_pptx.py`
- **Procédure** :
  ```cmd
  python scripts/md_to_pptx.py cours/terminale/sequence-02
  ```
- Sortie : `sortie_pptx/terminale/sequence-02/`

## Règles obligatoires

1. **Format 16:9** (13.333" × 7.5").
2. **Barre de titre** sur chaque diapositive (bleu primaire #1F4E79, texte blanc, 24pt gras).
3. **Palette : 3 couleurs maximum** (bleu #1F4E79, vert #2E7D32, orange #E8A13D).
4. **Diapositive de titre** pour le document principal (# Titre principal).
5. **Diapositive de section** pour chaque ## Titre de section.
6. **Sous-titres** (###) et **paragraphes** affichés comme contenu sur la diapositive courante.
7. **Tableaux** : résumé textuel simplifié sur une diapositive dédiée.
8. **Pied de page** : mention "cours-bacpro-mee — Séquence 02 — À VÉRIFIER selon le référentiel" sur chaque diapositive (9pt, gris).
9. **Gras (**) et italique (*)** interprétés dans le Markdown.
10. **Zéro invention technique** : toute valeur technique non sourcée est marquée "À VÉRIFIER".
11. **Microsoft Office n'est pas requis** : python-pptx génère le format .pptx nativement.

## Dépendances

- `python-pptx` (pip, déjà installé)

## Note

Ce skill utilise python-pptx (Python), différent du skill Anthropics `anthropics/pptx` qui recommande pptxgenjs (npm). Les deux fonctionnent mais avec des stacks différentes.

## QA recommandée

Pour vérifier le rendu visuel, convertir le .pptx en PDF via LibreOffice puis en images avec pdftoppm (si LibreOffice est disponible).
