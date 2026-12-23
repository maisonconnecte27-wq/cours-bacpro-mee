#!/usr/bin/env python3
# scripts/build_pdf.py
# Compilation des documents de la séquence en PDF A4 avec Typst.
# Usage : python scripts/build_pdf.py <sequence_dir> [typst_exe_path]
# Exemple : python scripts/build_pdf.py cours/terminale/sequence-02

import sys
import os
import subprocess
from pathlib import Path

# Chemin par défaut de typst (winget)
DEFAULT_TYST = r"C:\Users\steph\AppData\Local\Microsoft\WinGet\Packages\Typst.Typst_Microsoft.Winget.Source_8wekyb3d8bbwe\typst-x86_64-pc-windows-msvc\typst.exe"

SCRIPTS_DIR = Path(__file__).resolve().parent

def find_typst(explicit_path=None):
    if explicit_path and os.path.exists(explicit_path):
        return explicit_path
    if os.path.exists(DEFAULT_TYST):
        return DEFAULT_TYST
    # Cherche dans le PATH
    result = subprocess.run(["where", "typst"], capture_output=True, text=True)
    if result.returncode == 0:
        return result.stdout.strip().splitlines()[0]
    return None

def md_to_typst_inline(md_text: str) -> str:
    """Conversion basique Markdown -> Typst (intégrée, pas de dépendance externe)."""
    lines = md_text.splitlines()
    out = []
    
    out.append("#set page(width: 210mm, height: 297mm, margin: 15mm)")
    out.append("#set text(font: \"Liberation Sans\", size: 10pt)")
    out.append("")
    
    in_table = False
    table_rows = []
    
    for line in lines:
        stripped = line.strip()
        
        if stripped == "":
            if in_table:
                out.append(table_to_typst(table_rows))
                table_rows = []
                in_table = False
            out.append("")
            continue
        
        if stripped.startswith("# "):
            if in_table:
                out.append(table_to_typst(table_rows))
                table_rows = []
                in_table = False
            out.append(f"= {stripped[2:]}")
            out.append("")
            continue
        
        if stripped.startswith("## "):
            if in_table:
                out.append(table_to_typst(table_rows))
                table_rows = []
                in_table = False
            out.append(f"== {stripped[3:]}")
            out.append("")
            continue
        
        if stripped.startswith("### "):
            if in_table:
                out.append(table_to_typst(table_rows))
                table_rows = []
                in_table = False
            out.append(f"=== {stripped[4:]}")
            out.append("")
            continue
        
        if stripped.startswith("|") and "|" in stripped:
            cells = [c.strip() for c in stripped.strip("|").split("|")]
            if not in_table:
                in_table = True
                table_rows = []
            if all(set(c) <= set("-: ") for c in cells):
                continue
            table_rows.append(cells)
            continue
        
        if in_table:
            out.append(table_to_typst(table_rows))
            table_rows = []
            in_table = False
        
        out.append(escape_typst(stripped))
        out.append("")
    
    if in_table:
        out.append(table_to_typst(table_rows))
    
    return "\n".join(out)


def table_to_typst(rows: list) -> str:
    if not rows:
        return ""
    ncols = len(rows[0])
    col_align = ", ".join("left" for _ in range(ncols))
    lines = [f"#table(columns: {ncols}, align: ({col_align}))"]
    for row in rows:
        cells = ", ".join(f"[{escape_typst(c)}]" for c in row)
        lines.append(f"  {cells},")
    return "\n".join(lines)


def escape_typst(text: str) -> str:
    text = text.replace("#", "\\#")
    text = text.replace("*", "\\*")
    text = text.replace("_", "\\_")
    return text


def build_sequence(sequence_dir, typst_path):
    seq_path = Path(sequence_dir)
    if not seq_path.exists():
        print(f"[ERREUR] Le dossier {sequence_dir} n'existe pas.")
        return False
    
    pdf_dir = Path("sortie_pdf") / seq_path.relative_to("cours")
    pdf_dir.mkdir(parents=True, exist_ok=True)
    
    tmp_dir = Path("sortie_pdf") / "_tmp_typst"
    tmp_dir.mkdir(parents=True, exist_ok=True)
    
    success = True
    
    for md_file in sorted(seq_path.rglob("*.md")):
        if md_file.name.lower() == "readme.md":
            continue
        
        rel = md_file.relative_to(seq_path)
        out_pdf = pdf_dir / rel.with_suffix(".pdf")
        out_pdf.parent.mkdir(parents=True, exist_ok=True)
        
        # Convertir MD -> TYP
        md_text = md_file.read_text(encoding="utf-8")
        typst_text = md_to_typst_inline(md_text)
        typ_file = tmp_dir / rel.with_suffix(".typ")
        typ_file.parent.mkdir(parents=True, exist_ok=True)
        typ_file.write_text(typst_text, encoding="utf-8")
        
        # Compiler TYP -> PDF avec Typst
        try:
            result = subprocess.run(
                [typst_path, "compile", str(typ_file), str(out_pdf)],
                capture_output=True, text=True, timeout=60
            )
            if result.returncode == 0:
                print(f"[OK] {rel} -> {out_pdf}")
            else:
                print(f"[ÉCHEC] {rel} : {result.stderr.strip()}")
                success = False
        except subprocess.TimeoutExpired:
            print(f"[ÉCHEC] {rel} : timeout")
            success = False
        except Exception as e:
            print(f"[ÉCHEC] {rel} : {e}")
            success = False
    
    return success

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage : python scripts/build_pdf.py <sequence_dir> [typst_exe_path]")
        sys.exit(1)
    
    typst_path = find_typst(sys.argv[2] if len(sys.argv) >= 3 else None)
    if not typst_path:
        print("[ERREUR] typst.exe introuvable. Indiquez le chemin en second argument.")
        sys.exit(1)
    
    print(f"Utilisation de typst : {typst_path}")
    ok = build_sequence(sys.argv[1], typst_path)
    sys.exit(0 if ok else 1)
