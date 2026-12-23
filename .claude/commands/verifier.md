---
name: verifier
description: Commande /verifier du projet cours-bacpro-mee.
---

# Commande : verifier

description: Vérifie les valeurs techniques, unités, normes et sécurité d'une séquence.
arguments:
  - name: sequence
    description: chemin vers le dossier de la séquence
    required: true
body: |
  Tu vas vérifier le contenu technique d'une séquence Bac Pro MEIE.

  PARAMÈTRE :
  - Séquence : {sequence} (chemin vers cours/<niveau>/sequence-XX/)

  ACTIONS (skill verificateur-technique) :
  1. Relit tous les fichiers de la séquence.
  2. Vérifie que toute valeur technique (pression, température, norme, puissance, débit, tension) est sourcée OU marquée "À VERIFIER".
  3. Vérifie la cohérence des unités (SI) et des symboles.
  4. Vérifie les rappels de sécurité : habilitation électrique, consignation, attestation d'aptitude fluides frigorigènes, EPI.
  5. Liste systématiquement chaque mention "À VERIFIER" dans un bloc "A VERIFIER - à confirmer par l'enseignant".
  6. Ne modifie pas le contenu : signale les anomalies (fichier, ligne, correction proposée).

