# Skill : typst

description: Compile un document Markdown en PDF A4 via Typst (v0.15.1) pour le projet cours-bacpro-mee.
mode: subagent

## Objet

Convertir le contenu Markdown d'une séquence Bac Pro MEIE en PDF A4, respectant la charte graphique du projet (marges 15 mm, 3 couleurs, en-tête/pied de page, zéro invention technique).

## Outils et chemins

- **Typst** : v0.15.1 (installé via winget)
- Chemin : `C:\Users\steph\AppData\Local\Microsoft\WinGet\Packages\Typst.Typst_Microsoft.Winget.Source_8wekyb3d8bbwe\typst-x86_64-pc-windows-msvc\typst.exe`
- **Scripts** :
  - `scripts/md_to_typst.py` : Markdown → Typst (.typ)
  - `scripts/build_pdf.py` : Typst → PDF (accepte le chemin de typst.exe en 2e argument)

## Procédure de compilation

```cmd
# 1. Convertir le Markdown en Typst
python scripts/md_to_typst.py cours/terminale/sequence-02

# 2. Compiler le .typ en PDF (chemin complet de typst.exe requis)
"C:\Users\steph\AppData\Local\Microsoft\WinGet\Packages\Typst.Typst_Microsoft.Winget.Source_8wekyb3d8bbwe\typst-x86_64-pc-windows-msvc\typst.exe" compile fichier.typ fichier.pdf
```

## Règles obligatoires

1. **Format A4, marges 15 mm** sur tous les côtés.
2. **Police gratuite et lisible** (DejaVu Sans ou Liberation Sans).
3. **Palette : 3 couleurs maximum**, cohérentes sur tous les documents.
4. **En-tête** : niveau, séquence, compétences visées.
5. **Pied de page** : numéro de page, date, nom de l'établissement.
6. **Lisible en noir et blanc** (contrastes suffisants sans compter sur la couleur).
7. **Zéro invention technique** : toute valeur technique non sourcée est marquée "À VÉRIFIER".
8. **Typst n'est pas dans le PATH** : toujours indiquer le chemin complet de typst.exe.

## Sortie

Les fichiers PDF sont générés dans `sortie_pdf/terminale/sequence-02/` (non commités sur Git, fichiers de build locaux).
