---
name: cours
description: Commande /cours du projet cours-bacpro-mee. Lance le skill cours avec un sujet en argument.
---

# Commande : cours

description: Produit un cours illustré (PDF) à partir d'un sujet, en utilisant le skill cours.

arguments:
  - name: sujet
    description: Sujet du cours à produire (ex: "Les détendeurs thermostatiques")
    required: true

body: |
  Tu vas produire un cours illustré sur le sujet : {sujet}.

  ACTIONS :
  1. Charge le skill `cours` (id : cours) avant d'écrire quoi que ce soit.
  2. Écrit le cours dans `cours/<nom-slug>/<nom-slug>.md` avec un en-tête YAML (titre, sous_titre, auteur, niveau, date).
  3. Le cours doit contenir : page de garde, sommaire, objectifs, au moins 1 schéma Mermaid par chapitre, au moins 1 illustration par chapitre, des encadrés (définition, à retenir, attention, exemple, astuce) et un quiz final.
  4. Génère les schémas Mermaid et illustrations avec `generate_image`.
  5. Construit le PDF exclusivement avec `scripts/build_cours.py cours/<nom-slug>/<nom-slug>.md`.
  6. N'utilise pas wkhtmltopdf directement pour les cours.
  7. Après la construction, inspecte les pages avec `pdftoppm` et corrige les défauts (page vide, schéma coupé, texte illisible) avant de rendre le cours.
  8. Zéro invention : ne crée ni chiffre, ni date, ni source qui ne soit vérifié.
