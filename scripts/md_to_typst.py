#!/usr/bin/env python3
# scripts/md_to_typst.py
# Convertit un fichier Markdown basique en format Typst (.typ) pour compilation PDF A4.
# Usage : python scripts/md_to_typst.py <fichier.md> [fichier_sortie.typ]

import sys
import re
from pathlib import Path

def md_to_typst(md_text: str) -> str:
    lines = md_text.splitlines()
    out = []
    
    # En-tête Typst
    out.append("#set page(width: 210mm, height: 297mm, margin: 15mm)")
    out.append("#set text(font: \"Liberation Sans\", size: 10pt)")
    out.append("")
    
    in_table = False
    table_rows = []
    
    for line in lines:
        stripped = line.strip()
        
        # Ligne vide
        if stripped == "":
            if in_table:
                # Fin de table
                out.append(table_to_typst(table_rows))
                table_rows = []
                in_table = False
            out.append("")
            continue
        
        # Titre # 
        if stripped.startswith("# "):
            if in_table:
                out.append(table_to_typst(table_rows))
                table_rows = []
                in_table = False
            out.append(f"= {stripped[2:]}")
            out.append("")
            continue
        
        # Titre ##
        if stripped.startswith("## "):
            if in_table:
                out.append(table_to_typst(table_rows))
                table_rows = []
                in_table = False
            out.append(f"== {stripped[3:]}")
            out.append("")
            continue
        
        # Titre ###
        if stripped.startswith("### "):
            if in_table:
                out.append(table_to_typst(table_rows))
                table_rows = []
                in_table = False
            out.append(f"=== {stripped[4:]}")
            out.append("")
            continue
        
        # Table (ligne commençant par |)
        if stripped.startswith("|") and stripped.endswith("|") or (stripped.startswith("|") and "|" in stripped[1:]):
            cells = [c.strip() for c in stripped.strip("|").split("|")]
            if not in_table:
                in_table = True
                table_rows = []
            # Ignorer la ligne de séparation |---|---|
            if all(set(c) <= set("-: ") for c in cells):
                continue
            table_rows.append(cells)
            continue
        
        # Pas une table, mais on était dans une table -> fermer
        if in_table:
            out.append(table_to_typst(table_rows))
            table_rows = []
            in_table = False
        
        # Paragraphe normal
        out.append(stripped)
        out.append("")
    
    # Fermer une table en fin de fichier
    if in_table:
        out.append(table_to_typst(table_rows))
    
    return "\n".join(out)


def table_to_typst(rows: list) -> str:
    if not rows:
        return ""
    ncols = len(rows[0])
    # Aligner toutes les colonnes à gauche
    col_align = ", ".join("left" for _ in range(ncols))
    lines = [f"#table(columns: {ncols}, align: ({col_align}))"]
    for row in rows:
        cells = ", ".join(f"[{escape_typst(c)}]" for c in row)
        lines.append(f"  {cells},")
    return "\n".join(lines)


def escape_typst(text: str) -> str:
    # Échapper les caractères spéciaux Typst
    text = text.replace("#", "\\#")
    text = text.replace("*", "\\*")
    text = text.replace("_", "\\_")
    return text


def main():
    if len(sys.argv) < 2:
        print("Usage : python scripts/md_to_typst.py <fichier.md> [fichier_sortie.typ]")
        sys.exit(1)
    
    md_path = Path(sys.argv[1])
    if not md_path.exists():
        print(f"[ERREUR] {md_path} n'existe pas.")
        sys.exit(1)
    
    md_text = md_path.read_text(encoding="utf-8")
    typst_text = md_to_typst(md_text)
    
    if len(sys.argv) >= 3:
        out_path = Path(sys.argv[2])
    else:
        out_path = md_path.with_suffix(".typ")
    
    out_path.write_text(typst_text, encoding="utf-8")
    print(f"[OK] {md_path} -> {out_path}")


if __name__ == "__main__":
    main()
