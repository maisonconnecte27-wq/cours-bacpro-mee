# OPENCODE.md - Règles spécifiques OpenCode - Projet cours-bacpro-mee

Ce fichier contient les instructions chargées automatiquement par OpenCode via `opencode.jsonc`.
Les règles de rédaction et la charte du projet sont identiques pour les deux outils ; ce fichier
est la version dédiée à OpenCode.

## Public
Bac Pro Maintenance et Efficacité Énergétique (2nde, 1ère, Terminale).
Installations concernées : thermiques, climatisation, ventilation, ECS (eau chaude sanitaire), traitement de l'eau.

## Référentiel (à vérifier sur sti.eduscol.education.fr)
- Référentiel du Bac Pro MEIE en vigueur par niveau : arrêté du 20 mai 2021.
- Vérifier s'il existe un arrêté du 24 juillet 2026 (éventuelle mise à jour).
- Chaque séquence cite les compétences et les savoirs associés du référentiel, niveau par niveau.
- Lien : https://sti.eduscol.education.fr/

## Rédaction
- Français simple, phrases courtes.
- Définir tout terme technique à sa première occurrence.
- Inclure des rappels de sécurité : habilitation électrique, consignation, manipulation des fluides frigorigènes (attestation d'aptitude), port des EPI.

## Charte A4 (documents sortis en PDF)
- Format A4, marges 15 mm.
- Une police gratuite et lisible (ex. DejaVu Sans, Liberation Sans).
- Palette : 3 couleurs maximum, cohérente sur tous les documents.
- Pictogrammes cohérents (sécurité, outil, vérification, fiche synthèse).
- En-tête : niveau, séquence, compétences visées.
- Pied de page : numéro de page, date, nom de l'établissement.
- Lisible en noir et blanc (contrastes suffisants sans couleur).

## Zéro invention technique
Toute valeur technique (pression, température, norme, puissance, débit, tension...) doit être :
- sourcée (référentiel, fiche constructeur, norme), OU
- marquée "À VÉRIFIER".

## Schémas et photos
- Schémas : SVG vectoriel uniquement.
- Photos : uniquement libres de droits (Wikimedia Commons, Unsplash, Pexels, Pixabay).
- Crédit de chaque photo noté dans /assets/CREDITS.md.

## Méthode de travail
- Une séquence ou un simulateur à la fois.
- Petites étapes.
- Commit après chaque séquence ou simulateur terminé.

## Compatibilité
- OpenCode : ce fichier est chargé automatiquement (opencode.jsonc : `instructions: [".claude/OPENCODE.md"]`).
- Claude Code : voir CLAUDE.md (fichier dédié, sans import de ce fichier).
