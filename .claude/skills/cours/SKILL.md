---
name: Cours
description: A utiliser des qu'on demande de produire un cours, un support pedagogique, une fiche de revision ou un PDF de formation. Impose schemas Mermaid, illustrations, encadres colores et mise en page A4 soignee.
---

# Production d'un cours illustre (PDF)

## Regles obligatoires
- Chaque cours contient : page de garde, sommaire, objectifs, au moins 1 schema Mermaid par chapitre, au moins 1 illustration par chapitre, des encadres, un quiz final.
- Zero invention : ne jamais inventer de chiffres, dates ou sources. Si une donnee manque, la signaler.
- Une idee = un visuel : prefere un schema a un long paragraphe.

## Etapes
1. Lire `references/exemple.md` pour la structure et la syntaxe exacte.
2. Ecrire le cours dans `cours/<nom>/<nom>.md` (en-tete YAML : titre, sous_titre, auteur, niveau, date).
3. Schemas : bloc ```mermaid dans le Markdown (converti automatiquement en PNG).
4. Illustrations : generer avec `generate_image` (style unique : illustration plate, palette bleu #1F4E79 et orange #E67E22, fond blanc), enregistrer dans `cours/<nom>/img/`, inserer avec `![Legende](img/fichier.png)`.
5. Encadres : `> [!DEFINITION]`, `> [!RETENIR]`, `> [!ATTENTION]`, `> [!EXEMPLE]`, `> [!ASTUCE]` suivis de lignes `> texte`.
6. Construire : `python scripts/build_cours.py cours/<nom>/<nom>.md` (chemin du script relatif a ce dossier de skill).
7. Verifier : `pdftoppm -r 60 -png <fichier>.pdf verif` puis regarder chaque page : pas de page quasi vide, pas de schema coupe, texte lisible. Corriger et relancer.

## Fichiers
- `scripts/build_cours.py` : Markdown -> Mermaid -> HTML -> PDF
- `assets/cours.css` : charte graphique
- `references/exemple.md` : cours modele
