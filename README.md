# cours-bacpro-mee

Ressources pédagogiques pour le Bac Pro Maintenance et Efficacité Énergétique (2nde, 1ère, Terminale).

## Compatibilité
Ce dépôt est conçu pour fonctionner avec **OpenCode** et **Claude Code**.

- **OpenCode** lit `AGENTS.md` (décrit dans `opencode.jsonc` via `instructions: ["AGENTS.md"]`).
- **Claude Code** lit `CLAUDE.md`, qui fait importer `@AGENTS.md`. Si l'import `@AGENTS.md` n'est pas supporté par votre version de Claude Code, remplacez cette directive par une copie du contenu de `AGENTS.md` (ou créez un lien symbolique `CLAUDE.md` vers `AGENTS.md`) et signalez-le dans ce README.

## Arborescence
- `referentiel/` : PDF éduscol + résumés .md des compétences et savoirs par niveau.
- `cours/{seconde,premiere,terminale}/sequence-XX/` : 7 sous-dossiers par séquence.
- `assets/` : schémas, photos, icônes, logos + `CREDITS.md`.
- `templates/` : modèles A4.
- `simulateurs/` : simulateurs pédagogiques.
- `scripts/` : scripts utilitaires.
- `sortie_pdf/` : PDF générés.

## Règles
Voir `AGENTS.md` (règles de rédaction, charte A4, zéro invention technique, schémas SVG, photos libres de droits, méthode de travail).

## Configuration
- `opencode.jsonc` : configuration OpenCode (pas de clé en clair, OmniRoute configuré globalement).
- `.claude/settings.json` : permissions projet pour Claude Code.
- `.mcp.json` : serveurs MCP déclarés pour Claude Code (github, filesystem, fetch, playwright, context7).
- `.gitignore` : secrets, caches, node_modules, sortie_pdf.

## Activation des outils système
Dans chaque nouveau terminal PowerShell, activez la chaîne d'outils :
```powershell
cd C:\Users\steph\cours-bacpro-mee
& ./tools/activate.ps1
```
Ceci ajoute au PATH : Java (PlantUML), ImageMagick (magick), et les outils locaux du projet.

## Compétences (skills) importées
Les compétences `pdf`, `docx`, `pptx`, `xlsx`, `frontend-design` proviennent du dépôt `anthropics/skills` (licence Apache 2.0, dépôt maintenu). Elles sont installées dans `.claude/skills/anthropics/`. Voir `assets/SKILLS_LICENCES.md`.

## Modèles OpenCode
Les agents `redacteur-cours` et `dev-simulateur` utilisent le modèle `omniroute/omniroute-combo` (fournisseur OmniRoute configuré globalement, aucune clé en clair dans le dépôt). En cas de quota atteint, OpenCode bascule automatiquement sur le modèle global par défaut.
