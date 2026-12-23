---
name: pronote
description: Commande /pronote du projet cours-bacpro-mee.
---

# Commande : pronote

description: Produit le cahier de texte en texte brut pour l'import Pronote.
arguments:
  - name: sequence
    description: chemin vers le dossier de la séquence
    required: true
body: |
  Tu vas produire le cahier de texte en texte brut pour Pronote.

  PARAMÈTRE :
  - Séquence : {sequence} (chemin vers cours/<niveau>/sequence-XX/)

  ACTIONS (skill texte-pronote) :
  1. Rédige le contenu dans cours/<niveau>/sequence-XX/05_cahier_de_texte/.
  2. Texte brut uniquement : pas de gras, italique, tableau, markdown complexe.
  3. Une ligne par activité/date : objet, durée, compétence travaillée, devoir à faire.
  4. Encodage UTF-8, fins de ligne compatibles Pronote (import texte).

