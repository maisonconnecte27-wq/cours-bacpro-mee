# Règles de production de cours

- Toute demande de cours, de support pédagogique, de fiche ou de PDF de formation DOIT passer par le skill `cours` : charge-le avec l'outil `skill` (id `cours`) avant d'écrire quoi que ce soit.
- Tout cours doit contenir : une page de garde, un sommaire, des schémas Mermaid (au moins un par chapitre), des illustrations (au moins une par chapitre), des encadrés (définition, à retenir, attention, exemple, astuce) et un quiz final.
- Le PDF se construit uniquement avec `scripts/build_cours.py` du skill. N'utilise plus wkhtmltopdf pour les cours.
- Après la construction, inspecte les pages avec `pdftoppm` et corrige les défauts (page vide, schéma coupé, texte illisible) avant de rendre le cours.
- Zéro invention : ne crée ni chiffre, ni date, ni source qui ne soit vérifié.
