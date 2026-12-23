#!/usr/bin/env python3
# scripts/html_to_pdf.py
# Convertit les fichiers HTML en PDF avec wkhtmltopdf.
# Usage : python scripts/html_to_pdf.py <html_dir> [wkhtmltopdf_path]

import sys
import os
import subprocess
from pathlib import Path

DEFAULT_WKHTMLTOPDF = r"C:\Program Files\wkhtmltopdf\bin\wkhtmltopdf.exe"

def find_wkhtmltopdf(explicit_path=None):
    if explicit_path and os.path.exists(explicit_path):
        return explicit_path
    if os.path.exists(DEFAULT_WKHTMLTOPDF):
        return DEFAULT_WKHTMLTOPDF
    result = subprocess.run(["where", "wkhtmltopdf"], capture_output=True, text=True)
    if result.returncode == 0:
        return result.stdout.strip().splitlines()[0]
    return None

def convert_html_to_pdf(html_file, pdf_file, wkhtmltopdf_path):
    """Convertit un fichier HTML en PDF avec wkhtmltopdf."""
    try:
        result = subprocess.run(
            [
                wkhtmltopdf_path,
                "--page-size", "A4",
                "--margin-top", "15mm",
                "--margin-bottom", "15mm",
                "--margin-left", "15mm",
                "--margin-right", "15mm",
                "--encoding", "UTF-8",
                "--footer-center", "Page [page] / [topage]",
                "--footer-font-size", "8",
                "--footer-font-name", "Liberation Sans",
                "--header-left", "Bac Pro MEIE — Terminale — Séquence 02",
                "--header-right", "Manipulation des fluides frigorigènes",
                "--header-font-size", "8",
                "--header-font-name", "Liberation Sans",
                "--print-media-type",
                str(html_file),
                str(pdf_file),
            ],
            capture_output=True, text=True, timeout=60
        )
        if result.returncode == 0:
            print(f"[OK] {html_file.name} -> {pdf_file}")
            return True
        else:
            print(f"[ÉCHEC] {html_file.name} : {result.stderr.strip()}")
            return False
    except subprocess.TimeoutExpired:
        print(f"[ÉCHEC] {html_file.name} : timeout")
        return False
    except Exception as e:
        print(f"[ÉCHEC] {html_file.name} : {e}")
        return False

def convert_sequence(html_dir):
    html_path = Path(html_dir)
    if not html_path.exists():
        print(f"[ERREUR] Le dossier {html_dir} n'existe pas.")
        return False

    # Répertoire de sortie PDF : même arborescence sous sortie_pdf
    pdf_dir = Path("sortie_pdf") / html_path.relative_to("sortie_html")
    pdf_dir.mkdir(parents=True, exist_ok=True)

    wk = find_wkhtmltopdf()
    if not wk:
        print("[ERREUR] wkhtmltopdf introuvable.")
        return False

    print(f"Utilisation de wkhtmltopdf : {wk}")
    success = True

    for html_file in sorted(html_path.rglob("*.html")):
        if html_file.name.lower() == "style.css":
            continue

        rel = html_file.relative_to(html_path)
        out_pdf = pdf_dir / rel.with_suffix(".pdf")
        out_pdf.parent.mkdir(parents=True, exist_ok=True)

        if not convert_html_to_pdf(html_file, out_pdf, wk):
            success = False

    return success


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage : python scripts/html_to_pdf.py <html_dir>")
        sys.exit(1)
    
    ok = convert_sequence(sys.argv[1])
    sys.exit(0 if ok else 1)
