---
name: nouvelle-sequence
description: Commande /nouvelle-sequence du projet cours-bacpro-mee.
---

# Commande : nouvelle-sequence

description: Crée l'arborescence complète d'une nouvelle séquence pédagogique.
arguments:
  - name: niveau
    description: seconde | premiere | terminale
    required: true
  - name: titre
    description: titre court de la séquence (ex: chaudiere-condensation)
    required: true
body: |
  Tu vas créer une nouvelle séquence pédagogique pour le cours Bac Pro MEIE.

  PARAMÈTRES :
  - Niveau : {niveau}
  - Titre : {titre}

  ACTIONS :
  1. Crée le dossier cours/<niveau>/sequence-XX/ (XX = prochain numéro libre pour ce niveau).
  2. Crée les 7 sous-dossiers :
     01_dossier_ressources/
     02_dossier_reponses/
     03_fiche_synthese/
     04_deroule_pedagogique/
     05_cahier_de_texte/
     06_evaluation_formative/
     07_evaluation_sommative/
  3. Dans 03_fiche_synthese/, rédige la fiche synthèse (skill fiche-synthese) citant compétences et savoirs du référentiel Bac Pro MEIE (arrêté du 20 mai 2021, vérifier sti.eduscol.education.fr).
  4. Commit après création.

  Règles : français simple, zéro invention technique (valeurs sourcées ou "À VERIFIER"), rappels de sécurité.

