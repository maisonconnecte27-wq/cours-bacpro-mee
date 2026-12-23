# Traçabilité des compétences (skills) importées

## Provenance
Toutes les compétences ci-dessous proviennent du dépôt **anthropics/skills** :
- Dépôt : https://github.com/anthropics/skills
- Licence : Apache 2.0 (mentionné dans le README du dépôt)
- Statut : dépôt maintenu, actif
- Date d'import : 2026-12-23

## Compétences importées dans .claude/skills/anthropics/

| Compétence | Dossier source | Fichiers importés | Rôle dans le projet |
|------------|---------------|-------------------|---------------------|
| pdf | skills/pdf | 13 fichiers | Manipulation PDF (extraction texte/tableaux, fusion, division, formulaires) |
| docx | skills/docx | 72 fichiers | Manipulation documents Word |
| pptx | skills/pptx | 68 fichiers | Manipulation présentations PowerPoint |
| xlsx | skills/xlsx | 63 fichiers | Manipulation classeurs Excel |
| frontend-design | skills/frontend-design | 2 fichiers | Conception d'interfaces web |

## Compétences maison (créées pour ce projet)

| Compétence | Dossier | Rôle |
|------------|---------|------|
| charte-a4-mee | .claude/skills/charte-a4-mee/ | Charte graphique A4 (marges 15 mm, 3 couleurs, en-tête/pied de page) |
| schema-cvc-normalise | .claude/skills/schema-cvc-normalise/ | Schémas CVC normalisés en SVG |
| fiche-synthese | .claude/skills/fiche-synthese/ | Rédaction de fiches synthèse de séquence |
| evaluation-bac-pro | .claude/skills/evaluation-bac-pro/ | Sujets, corrigés, barèmes par compétence |
| texte-pronote | .claude/skills/texte-pronote/ | Cahier de texte en texte brut pour Pronote |
| simulateur-pedagogique | .claude/skills/simulateur-pedagogique/ | Développement de simulateurs pédagogiques web |

## Découverte OpenCode
La découverte des skills depuis `.claude/skills` est déclarée dans `opencode.jsonc` :
```jsonc
"skills": ["./.claude/skills"]
```

## Licence des skills maison
Toutes les skills maison sont créées spécifiquement pour ce projet, aucun tiers n'est concerné.
