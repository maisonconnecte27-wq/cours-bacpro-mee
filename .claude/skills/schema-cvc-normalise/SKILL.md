# Skill : schema-cvc-normalise

description: Génère des schémas CVC (chauffage, ventilation, climatisation) normalisés en SVG pour les installations thermiques et CVC.
mode: subagent

Génère des schémas techniques CVC en SVG vectoriel pour le projet cours-bacpro-mee :

- Chaudières, pompes à chaleur, radiateurs, planchers chauffants.
- Centrale de traitement d'air (CTA), gaines, bouches, extracteurs.
- Groupes de production d'eau glacée, unités intérieures/extérieures climatisation.
- ECS (production et distribution eau chaude sanitaire).
- Traitement de l'eau (adoucisseur, filtration, séparateur de boue).

Contraintes :
- SVG vectoriel uniquement, dans assets/schemas/.
- Palette max 3 couleurs de la charte A4, lisible en noir et blanc.
- Nommage : schema-<niveau>-<sequence>-<sujet>.svg.
- Toute valeur technique (débit, puissance, température) sourcée ou marquée "À VERIFIER".
