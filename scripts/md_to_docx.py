#!/usr/bin/env python3
# scripts/md_to_docx.py
# Convertit un fichier Markdown en Word (.docx) avec python-docx.
# Usage : python scripts/md_to_docx.py <sequence_dir> [output_dir]

import sys
import re
from pathlib import Path

try:
    from docx import Document
    from docx.shared import Pt, Cm, RGBColor
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.enum.table import WD_TABLE_ALIGNMENT
    from docx.oxml.ns import qn
    from docx.oxml import OxmlElement
except ImportError:
    print("[ERREUR] python-docx n'est pas installé : pip install python-docx")
    sys.exit(1)

# Palette de la charte cours-bacpro-mee (3 couleurs max)
COULEUR_PRINCIPALE = RGBColor(0x1F, 0x4E, 0x79)   # bleu foncé - titres
COULEUR_SECONDAIRE = RGBColor(0x2E, 0x7D, 0x32)   # vert - sécurité
COULEUR_ACCENT = RGBColor(0xE8, 0xA1, 0x3D)       # orange - avertissements
COULEUR_GRIS = RGBColor(0x55, 0x55, 0x55)


def set_cell_background(cell, hex_color):
    """Met une couleur de fond sur une cellule de tableau."""
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), hex_color)
    tcPr.append(shd)


def set_cell_borders(cell, color="999999", size="4"):
    """Met des bordures sur une cellule."""
    tcPr = cell._tc.get_or_add_tcPr()
    borders = OxmlElement('w:tcBorders')
    for edge in ('top', 'left', 'bottom', 'right'):
        el = OxmlElement(f'w:{edge}')
        el.set(qn('w:val'), 'single')
        el.set(qn('w:sz'), size)
        el.set(qn('w:space'), '0')
        el.set(qn('w:color'), color)
        borders.append(el)
    tcPr.append(borders)


def add_paragraph_with_runs(doc, text, style=None, align=None, space_after=6):
    """Ajoute un paragraphe avec gestion du gras (**) et italique (*)."""
    para = doc.add_paragraph(style=style)
    if align is not None:
        para.alignment = align
    para.paragraph_format.space_after = Pt(space_after)

    # Découper selon les marqueurs ** et *
    parts = re.split(r'(\*\*.+?\*\*|\*.+?\*)', text)
    for part in parts:
        if part.startswith('**') and part.endswith('**'):
            run = para.add_run(part[2:-2])
            run.bold = True
        elif part.startswith('*') and part.endswith('*') and len(part) > 2:
            run = para.add_run(part[1:-1])
            run.italic = True
        elif part:
            run = para.add_run(part)
    return para


def md_table_to_docx(doc, rows):
    """Convertit une liste de lignes (liste de cellules) en tableau Word."""
    if not rows:
        return
    ncols = len(rows[0])
    table = doc.add_table(rows=len(rows), cols=ncols)
    table.style = 'Table Grid'
    table.alignment = WD_TABLE_ALIGNMENT.CENTER

    for i, row in enumerate(rows):
        for j, cell_text in enumerate(row):
            cell = table.cell(i, j)
            cell.text = ''
            para = cell.paragraphs[0]
            run = para.add_run(cell_text)
            run.font.size = Pt(9)

            if i == 0:
                # En-tête : fond bleu, texte blanc, gras
                set_cell_background(cell, '1F4E79')
                run.font.bold = True
                run.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
            else:
                # Lignes alternées
                if i % 2 == 0:
                    set_cell_background(cell, 'F2F5F9')
            set_cell_borders(cell)

            # Réduire les marges internes de la cellule
            tcPr = cell._tc.get_or_add_tcPr()
            mar = OxmlElement('w:tcMar')
            for side, val in (('top', 40), ('left', 80), ('bottom', 40), ('right', 80)):
                el = OxmlElement(f'w:{side}')
                el.set(qn('w:w'), str(val))
                el.set(qn('w:type'), 'dxa')
                mar.append(el)
            tcPr.append(mar)


def convert_md_to_docx(md_path, output_path):
    """Convertit un fichier Markdown en DOCX."""
    md_text = md_path.read_text(encoding="utf-8")
    lines = md_text.splitlines()

    doc = Document()

    # Marges A4 (15 mm)
    for section in doc.sections:
        section.top_margin = Cm(1.5)
        section.bottom_margin = Cm(1.5)
        section.left_margin = Cm(1.5)
        section.right_margin = Cm(1.5)

    titre_doc = None
    in_table = False
    table_rows = []

    for line in lines:
        stripped = line.strip()

        if stripped == "":
            if in_table:
                md_table_to_docx(doc, table_rows)
                table_rows = []
                in_table = False
            continue

        # Titre #
        if stripped.startswith("# "):
            if in_table:
                md_table_to_docx(doc, table_rows)
                table_rows = []
                in_table = False
            titre_doc = stripped[2:].strip()
            h = doc.add_heading(stripped[2:].strip(), level=0)
            for run in h.runs:
                run.font.color.rgb = COULEUR_PRINCIPALE
                run.font.size = Pt(20)
            continue

        # Titre ##
        if stripped.startswith("## "):
            if in_table:
                md_table_to_docx(doc, table_rows)
                table_rows = []
                in_table = False
            h = doc.add_heading(stripped[3:].strip(), level=1)
            for run in h.runs:
                run.font.color.rgb = COULEUR_PRINCIPALE
                run.font.size = Pt(16)
            continue

        # Titre ###
        if stripped.startswith("### "):
            if in_table:
                md_table_to_docx(doc, table_rows)
                table_rows = []
                in_table = False
            h = doc.add_heading(stripped[4:].strip(), level=2)
            for run in h.runs:
                run.font.color.rgb = COULEUR_SECONDAIRE
                run.font.size = Pt(13)
            continue

        # Tableau
        if stripped.startswith("|") and "|" in stripped:
            cells = [c.strip() for c in stripped.strip("|").split("|")]
            if not in_table:
                in_table = True
                table_rows = []
            if all(set(c) <= set("-: ") for c in cells):
                continue
            table_rows.append(cells)
            continue

        # Fin de tableau
        if in_table:
            md_table_to_docx(doc, table_rows)
            table_rows = []
            in_table = False

        # Paragraphe normal
        add_paragraph_with_runs(doc, stripped)

    if in_table:
        md_table_to_docx(doc, table_rows)

    # Pied de page avec mention À VÉRIFIER / charte
    for section in doc.sections:
        footer = section.footer
        fp = footer.paragraphs[0]
        fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = fp.add_run("cours-bacpro-mee — Séquence 02 — Manipulation des fluides frigorigènes — À VÉRIFIER selon le référentiel")
        run.font.size = Pt(8)
        run.font.color.rgb = COULEUR_GRIS

    doc.save(output_path)
    print(f"[OK] {md_path.name} -> {output_path}")
    return titre_doc


def convert_sequence(sequence_dir, output_dir=None):
    seq_path = Path(sequence_dir)
    if not seq_path.exists():
        print(f"[ERREUR] Le dossier {sequence_dir} n'existe pas.")
        return False

    if output_dir is None:
        output_dir = Path("sortie_docx") / seq_path.relative_to("cours")
    else:
        output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    success = True
    for md_file in sorted(seq_path.rglob("*.md")):
        if md_file.name.lower() == "readme.md":
            continue
        rel = md_file.relative_to(seq_path)
        out_docx = output_dir / rel.with_suffix(".docx")
        out_docx.parent.mkdir(parents=True, exist_ok=True)
        try:
            convert_md_to_docx(md_file, out_docx)
        except Exception as e:
            print(f"[ÉCHEC] {rel} : {e}")
            success = False

    return success


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage : python scripts/md_to_docx.py <sequence_dir> [output_dir]")
        sys.exit(1)
    out = sys.argv[2] if len(sys.argv) > 2 else None
    ok = convert_sequence(sys.argv[1], out)
    sys.exit(0 if ok else 1)
