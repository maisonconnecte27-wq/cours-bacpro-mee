---
name: nouveau-simulateur
description: Commande /nouveau-simulateur du projet cours-bacpro-mee.
---

# Commande : nouveau-simulateur

description: Crée un simulateur pédagogique interactif pour une installation thermique ou CVC.
arguments:
  - name: systeme
    description: nom du système (ex: chaudiere-condensation, cta, climatisation, ecs, traitement-eau)
    required: true
body: |
  Tu vas créer un simulateur pédagogique.

  PARAMÈTRE :
  - Système : {systeme}

  ACTIONS (skill simulateur-pedagogique) :
  1. Crée simulateurs/<systeme>/.
  2. Stack : HTML/JS vanilla, Vite, Three.js (3D), D3 (graphiques), Plotly/Chart.js (graphiques).
  3. Valeurs techniques sourcées ou marquées "À VERIFIER" (pas d'invention).
  4. Code commenté, lisible, sans dépendance payante.
  5. Accessible hors ligne autant que possible.
  6. Commit après achèvement.

