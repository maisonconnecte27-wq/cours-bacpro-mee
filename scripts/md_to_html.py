#!/usr/bin/env python3
# scripts/md_to_html.py
# Convertit un fichier Markdown basique en HTML avec la charte cours-bacpro-mee.
# Usage : python scripts/md_to_html.py <sequence_dir>

import sys
import re
import html
from pathlib import Path

TEMPLATE_PATH = Path(__file__).resolve().parent.parent / "templates" / "html" / "template.html"
CSS_PATH = Path(__file__).resolve().parent.parent / "templates" / "html" / "style.css"
CSS_CONTENT = CSS_PATH.read_text(encoding="utf-8")

def inline_to_html(text: str) -> str:
    """Convertit le markdown inline (**, _, etc.) en HTML."""
    text = text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    text = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', text)
    text = re.sub(r'\*(.+?)\*', r'<em>\1</em>', text)
    text = re.sub(r'__(.+?)__', r'<strong>\1</strong>', text)
    text = re.sub(r'_(.+?)_', r'<em>\1</em>', text)
    # Mention À VÉRIFIER en orange
    text = text.replace("À VÉRIFIER", '<span class="a-verifier">À VÉRIFIER</span>')
    return text


def md_to_html(md_text: str, titre: str = "", is_cover: bool = False) -> str:
    lines = md_text.splitlines()
    out = []
    
    # Page de garde
    if is_cover and titre:
        out.append('<div class="page-cover">')
        out.append('<div class="etablissement">LYCÉE PROFESSIONNEL — Maintenance et Efficacité Énergétique</div>')
        out.append(f"<h1>{titre}</h1>")
        out.append('<div class="bandeau">Durée : 4 h &nbsp;|&nbsp; Niveau : Première / Terminale MEE &nbsp;|&nbsp; Référence : MEE-FRO-02</div>')
        out.append('<div class="sous-titre">Cycle frigorifique · Fluides frigorigènes · Sécurité · F-Gaz</div>')
        out.append('</div>')
        out.append('<div class="page-break"></div>')
        return "\n".join(out)
    
    # Titre normal (h1)
    if titre:
        out.append(f"<h1>{titre}</h1>")
    
    in_table = False
    table_rows = []
    
    for line in lines:
        stripped = line.strip()
        
        if stripped == "":
            if in_table:
                out.append(table_to_html(table_rows))
                table_rows = []
                in_table = False
            out.append("")
            continue
        
        # Titre #
        if stripped.startswith("# "):
            if in_table:
                out.append(table_to_html(table_rows))
                table_rows = []
                in_table = False
            out.append(f"<h1>{stripped[2:]}</h1>")
            continue
        
        # Titre ##
        if stripped.startswith("## "):
            if in_table:
                out.append(table_to_html(table_rows))
                table_rows = []
                in_table = False
            out.append(f"<h2>{stripped[3:]}</h2>")
            continue
        
        # Titre ###
        if stripped.startswith("### "):
            if in_table:
                out.append(table_to_html(table_rows))
                table_rows = []
                in_table = False
            out.append(f"<h3>{stripped[4:]}</h3>")
            continue
        
        # Table
        if stripped.startswith("|") and "|" in stripped:
            cells = [c.strip() for c in stripped.strip("|").split("|")]
            if not in_table:
                in_table = True
                table_rows = []
            if all(set(c) <= set("-: ") for c in cells):
                continue
            table_rows.append(cells)
            continue
        
        # Fin de table
        if in_table:
            out.append(table_to_html(table_rows))
            table_rows = []
            in_table = False
        
        # Détecter les encadrés spéciaux
        para = inline_to_html(stripped)
        
        # Encadré sécurité
        if stripped.startswith("## SÉCURI") or stripped.startswith("## SÉCURITÉ"):
            out.append('<div class="securite">')
            out.append(f"<h3>{stripped}</h3>")
            continue
        
        if stripped.startswith("---") and out and out[-1].startswith('<div class="securite">'):
            out.append('</div>')
            continue
        
        # Encadré à vérifier
        if "À VÉRIFIER" in stripped and stripped.startswith("**"):
            out.append('<div class="encadré">')
            out.append(f"<p>{para}</p>")
            continue
        
        if stripped.startswith("---") and out and out[-1].startswith('<div class="encadré">'):
            out.append('</div>')
            continue
        
        out.append(f"<p>{para}</p>")
    
    if in_table:
        out.append(table_to_html(table_rows))
    
    # Fermer les encadrés non fermés
    while out and out[-1].startswith('<div class="'):
        out.append('</div>')
    
    return "\n".join(out)


def table_to_html(rows: list) -> str:
    if not rows:
        return ""
    lines = ['<table>']
    for i, row in enumerate(rows):
        tag = 'th' if i == 0 else 'td'
        cells = "".join(f"<{tag}>{html.escape(c)}</{tag}>" for c in row)
        lines.append(f"<tr>{cells}</tr>")
    lines.append('</table>')
    return "\n".join(lines)


def build_html(md_text: str, titre: str, is_cover: bool = False) -> str:
    body = md_to_html(md_text, titre, is_cover)
    
    template = TEMPLATE_PATH.read_text(encoding="utf-8")
    # Intégrer le CSS en inline (indispensable pour wkhtmltopdf qui ne résout pas les chemins relatifs)
    html_content = template.replace("{TITRE}", titre).replace(
        '<link rel="stylesheet" href="style.css">',
        f"<style>\n{CSS_CONTENT}\n</style>"
    ).replace("{CONTENU}", body)
    return html_content


def build_sequence(sequence_dir):
    seq_path = Path(sequence_dir)
    if not seq_path.exists():
        print(f"[ERREUR] Le dossier {sequence_dir} n'existe pas.")
        return False
    
    html_dir = Path("sortie_html") / seq_path.relative_to("cours")
    html_dir.mkdir(parents=True, exist_ok=True)
    
    success = True
    
    for md_file in sorted(seq_path.rglob("*.md")):
        if md_file.name.lower() == "readme.md":
            continue
        
        rel = md_file.relative_to(seq_path)
        out_html = html_dir / rel.with_suffix(".html")
        out_html.parent.mkdir(parents=True, exist_ok=True)
        
        md_text = md_file.read_text(encoding="utf-8")
        first_line = md_text.splitlines()[0] if md_text.splitlines() else ""
        titre = first_line[2:].strip() if first_line.startswith("# ") else md_file.stem
        
        # La première page de chaque fichier principal est une page de garde
        is_cover = (md_file.name in ["02_tableau_fluides_frigorigenes.md",
                                       "fiche_synthese.md",
                                       "deroule_pedagogique.md",
                                       "evaluation_sommative.md",
                                       "questions_eleve.md"])
        
        html_content = build_html(md_text, titre, is_cover)
        out_html.write_text(html_content, encoding="utf-8")
        print(f"[OK] {rel} -> {out_html}")
    
    return True


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage : python scripts/md_to_html.py <sequence_dir>")
        sys.exit(1)
    
    ok = build_sequence(sys.argv[1])
    sys.exit(0 if ok else 1)
