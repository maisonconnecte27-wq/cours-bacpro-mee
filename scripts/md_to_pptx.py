#!/usr/bin/env python3
# scripts/md_to_pptx.py
# Convertit un fichier Markdown en PowerPoint (.pptx) avec python-pptx.
# Usage : python scripts/md_to_pptx.py <sequence_dir> [output_dir]

import sys
import re
from pathlib import Path

try:
    from pptx import Presentation
    from pptx.util import Inches, Pt, Emu
    from pptx.dml.color import RGBColor
    from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
except ImportError:
    print("[ERREUR] python-pptx n'est pas installé : pip install python-pptx")
    sys.exit(1)

# Palette de la charte cours-bacpro-mee (3 couleurs max)
COULEUR_PRINCIPALE = RGBColor(0x1F, 0x4E, 0x79)   # bleu foncé - titres
COULEUR_SECONDAIRE = RGBColor(0x2E, 0x7D, 0x32)   # vert - sécurité
COULEUR_ACCENT = RGBColor(0xE8, 0xA1, 0x3D)       # orange - avertissements
COULEUR_FOND = RGBColor(0xF2, 0xF5, 0xF9)         # fond clair
COULEUR_GRIS = RGBColor(0x55, 0x55, 0x55)
COULEUR_BLANC = RGBColor(0xFF, 0xFF, 0xFF)


def add_slide_title(slide, text, prs, color=COULEUR_PRINCIPALE):
    """Ajoute une barre de titre en haut de la diapositive."""
    title_bar = slide.shapes.add_shape(
        1,  # rectangle
        Inches(0), Inches(0),
        prs.slide_width, Inches(0.9)
    )
    title_bar.fill.solid()
    title_bar.fill.fore_color.rgb = color
    title_bar.line.fill.background()
    tf = title_bar.text_frame
    tf.text = text
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.LEFT
    run = p.runs[0]
    run.font.size = Pt(24)
    run.font.bold = True
    run.font.color.rgb = COULEUR_BLANC
    return title_bar


def add_textbox(slide, left, top, width, height, lines, font_size=16, color=None, bold=False):
    """Ajoute un bloc de texte avec lignes."""
    tb = slide.shapes.add_textbox(left, top, width, height)
    tf = tb.text_frame
    tf.word_wrap = True
    first = True
    for line in lines:
        if first:
            p = tf.paragraphs[0]
            first = False
        else:
            p = tf.add_paragraph()
        p.text = line
        for run in p.runs:
            run.font.size = Pt(font_size)
            if color:
                run.font.color.rgb = color
            run.font.bold = bold
        p.space_after = Pt(6)
    return tb


def md_inline_to_runs(paragraph, text, font_size=16, color=None):
    """Ajoute du texte avec **gras** et *italique* à un paragraphe."""
    parts = re.split(r'(\*\*.+?\*\*|\*.+?\*)', text)
    for part in parts:
        if part.startswith('**') and part.endswith('**'):
            run = paragraph.add_run(part[2:-2])
            run.font.bold = True
        elif part.startswith('*') and part.endswith('*') and len(part) > 2:
            run = paragraph.add_run(part[1:-1])
            run.font.italic = True
        elif part:
            run = paragraph.add_run(part)
        run.font.size = Pt(font_size)
        if color:
            run.font.color.rgb = color


def convert_md_to_pptx(md_path, output_path):
    """Convertit un fichier Markdown en PPTX (diapositives simples)."""
    md_text = md_path.read_text(encoding="utf-8")
    lines = md_text.splitlines()

    prs = Presentation()
    prs.slide_width = Inches(13.333)  # 16:9
    prs.slide_height = Inches(7.5)

    blank_layout = prs.slide_layouts[6]  # mise en page vierge

    titre_doc = None
    current_slide = None
    current_content_lines = []
    y_offset = 1.2  # pouces, sous le titre

    def flush_slide():
        nonlocal current_slide, current_content_lines, y_offset
        if current_slide is None:
            return
        # Ajouter le contenu accumulé
        if current_content_lines:
            add_textbox(
                current_slide,
                Inches(0.5), Inches(y_offset),
                prs.slide_width - Inches(1), Inches(prs.slide_height - y_offset - 0.5),
                current_content_lines,
                font_size=16,
                color=RGBColor(0x22, 0x22, 0x22)
            )
        current_content_lines = []
        y_offset = 1.2

    for line in lines:
        stripped = line.strip()

        if stripped == "":
            if current_content_lines:
                current_content_lines.append("")
            continue

        # Titre principal # -> nouvelle diapositive de titre
        if stripped.startswith("# "):
            flush_slide()
            titre_doc = stripped[2:].strip()
            slide = prs.slides.add_slide(blank_layout)
            add_slide_title(slide, titre_doc, prs, COULEUR_PRINCIPALE)
            add_textbox(
                slide,
                Inches(0.5), Inches(2.2),
                prs.slide_width - Inches(1), Inches(2),
                [titre_doc, "cours-bacpro-mee — Séquence 02 — Manipulation des fluides frigorigènes"],
                font_size=20,
                color=COULEUR_SECONDAIRE,
                bold=True
            )
            current_slide = slide
            continue

        # Titre ## -> nouvelle diapositive de section
        if stripped.startswith("## "):
            flush_slide()
            slide = prs.slides.add_slide(blank_layout)
            add_slide_title(slide, stripped[3:].strip(), prs, COULEUR_PRINCIPALE)
            current_slide = slide
            continue

        # Titre ### -> sous-titre sur la diapositive actuelle
        if stripped.startswith("### "):
            if current_slide is None:
                flush_slide()
                slide = prs.slides.add_slide(blank_layout)
                add_slide_title(slide, "Contenu", prs, COULEUR_PRINCIPALE)
                current_slide = slide
            current_content_lines.append(stripped[4:].strip())
            continue

        # Tableau -> résumé textuel simplifié sur une diapo dédiée
        if stripped.startswith("|") and "|" in stripped:
            flush_slide()
            slide = prs.slides.add_slide(blank_layout)
            add_slide_title(slide, "Tableau", prs, COULEUR_PRINCIPALE)
            cells = [c.strip() for c in stripped.strip("|").split("|")]
            if all(set(c) <= set("-: ") for c in cells):
                continue
            current_content_lines.append(" | ".join(cells))
            current_slide = slide
            # Ne pas flush immédiatement pour accumuler les lignes du tableau
            continue

        # Paragraphe normal
        if current_slide is None:
            flush_slide()
            slide = prs.slides.add_slide(blank_layout)
            add_slide_title(slide, "Contenu", prs, COULEUR_PRINCIPALE)
            current_slide = slide
        current_content_lines.append(stripped)

    flush_slide()

    # Pied de page sur chaque diapositive
    for slide in prs.slides:
        footer = slide.shapes.add_textbox(
            Inches(0.5), prs.slide_height - Inches(0.4),
            prs.slide_width - Inches(1), Inches(0.3)
        )
        tf = footer.text_frame
        tf.text = "cours-bacpro-mee — Séquence 02 — À VÉRIFIER selon le référentiel"
        for run in tf.paragraphs[0].runs:
            run.font.size = Pt(9)
            run.font.color.rgb = COULEUR_GRIS

    prs.save(output_path)
    print(f"[OK] {md_path.name} -> {output_path}")
    return titre_doc


def convert_sequence(sequence_dir, output_dir=None):
    seq_path = Path(sequence_dir)
    if not seq_path.exists():
        print(f"[ERREUR] Le dossier {sequence_dir} n'existe pas.")
        return False

    if output_dir is None:
        output_dir = Path("sortie_pptx") / seq_path.relative_to("cours")
    else:
        output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    success = True
    for md_file in sorted(seq_path.rglob("*.md")):
        if md_file.name.lower() == "readme.md":
            continue
        rel = md_file.relative_to(seq_path)
        out_pptx = output_dir / rel.with_suffix(".pptx")
        out_pptx.parent.mkdir(parents=True, exist_ok=True)
        try:
            convert_md_to_pptx(md_file, out_pptx)
        except Exception as e:
            print(f"[ÉCHEC] {rel} : {e}")
            success = False

    return success


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage : python scripts/md_to_pptx.py <sequence_dir> [output_dir]")
        sys.exit(1)
    out = sys.argv[2] if len(sys.argv) > 2 else None
    ok = convert_sequence(sys.argv[1], out)
    sys.exit(0 if ok else 1)
