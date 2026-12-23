# Skill : python-docx

description: Génère un document Word (.docx) à partir de Markdown via python-docx pour le projet cours-bacpro-mee.
mode: subagent

## Objet

Convertir le contenu Markdown d'une séquence Bac Pro MEIE en document Word (.docx) avec mise en page A4, charte graphique (3 couleurs), tableaux stylisés et pied de page.

## Outils et chemins

- **python-docx** : v1.2.0 (installé via pip)
- **Script** : `scripts/md_to_docx.py`
- **Procédure** :
  ```cmd
  python scripts/md_to_docx.py cours/terminale/sequence-02
  ```
- Sortie : `sortie_docx/terminale/sequence-02/`

## Règles obligatoires

1. **Format A4, marges 15 mm** sur tous les côtés.
2. **Police gratuite et lisible** (police par défaut de python-docx, lisible en N&B).
3. **Palette : 3 couleurs maximum** (bleu #1F4E79, vert #2E7D32, orange #E8A13D).
4. **Titres** : bleu primaire pour les niveaux 0, 1 et 2 ; vert secondaire pour le niveau 3.
5. **Tableaux** : bordures, en-tête bleu avec texte blanc, lignes alternées gris clair.
6. **Pied de page** : mention "cours-bacpro-mee — Séquence 02 — À VÉRIFIER selon le référentiel" sur chaque page.
7. **Gras (**) et italique (*)** interprétés dans le Markdown.
8. **Zéro invention technique** : toute valeur technique non sourcée est marquée "À VÉRIFIER".
9. **Microsoft Office n'est pas requis** : python-docx génère le format .docx nativement.

## Dépendances

- `python-docx` (pip, déjà installé)

## Note

Ce skill utilise python-docx (Python), différent du skill Anthropics `anthropics/docx` qui recommande docx-js (npm). Les deux fonctionnent mais avec des stacks différentes.
