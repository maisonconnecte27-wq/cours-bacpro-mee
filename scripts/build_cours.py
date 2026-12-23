#!/usr/bin/env python3
# scripts/build_cours.py
# Convertit un fichier Markdown (avec en-tête YAML) en PDF A4 soigné.
# Pipeline : Markdown -> Mermaid (images) -> HTML (CSS cours.css) -> PDF (wkhtmltopdf)
#
# Usage : python scripts/build_cours.py cours/<nom>/<nom>.md
#
# Dépendances : python (stdlib), wkhtmltopdf (via scripts/html_to_pdf.py ou appel direct)
#               generate_image (outil OpenCode) pour les blocs Mermaid et illustrations manquantes

import os
os.environ.setdefault("WEASYPRINT_DLL_DIRECTORIES", r"C:\msys64\ucrt64\bin")
os.environ["PATH"] = os.pathsep.join(
    p for p in os.environ["PATH"].split(os.pathsep) if "Tesseract" not in p
)

import sys
import re
import os
import subprocess
from pathlib import Path

# ---------------------------------------------------------------------------
# Chemins
# ---------------------------------------------------------------------------
PROJECT_ROOT = Path(__file__).resolve().parent.parent
CSS_PATH = PROJECT_ROOT / "assets" / "cours.css"
WKHTMLTOPDF = Path(r"C:\Program Files\wkhtmltopdf\bin\wkhtmltopdf.exe")

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def read_file(p: Path) -> str:
    return p.read_text(encoding="utf-8")


def write_file(p: Path, content: str) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content, encoding="utf-8")


def parse_front_matter(text: str):
    """Extrait le front-matter YAML (--- ... ---) et retourne (meta, body)."""
    meta = {}
    body = text
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n", text, re.DOTALL)
    if m:
        yaml_block = m.group(1)
        for line in yaml_block.splitlines():
            if ":" in line:
                key, val = line.split(":", 1)
                meta[key.strip()] = val.strip()
        body = text[m.end():]
    return meta, body


def slugify(text: str) -> str:
    """Crée un nom de fichier sûr à partir d'un titre."""
    s = re.sub(r"[^\w\s-]", "", text).strip().lower()
    return re.sub(r"[-\s]+", "-", s)


# ---------------------------------------------------------------------------
# Conversions Markdown -> HTML
# ---------------------------------------------------------------------------

MERMAID_COUNTER = [0]
ILLUSTRATION_COUNTER = [0]


def convert_mermaid_blocks(html: str, course_dir: Path, img_dir: Path):
    """Remplace chaque bloc ```mermaid ... ``` par une image générée."""
    def replacer(match):
        mermaid_code = match.group(1).strip()
        MERMAID_COUNTER[0] += 1
        idx = MERMAID_COUNTER[0]

        # Construire un prompt d'image à partir du code mermaid
        lines = [l.strip() for l in mermaid_code.splitlines() if l.strip()]
        nodes = []
        edges = []
        for l in lines:
            if "-->" in l or "---" in l or "-.->" in l:
                edges.append(l)
            elif "[" in l and "]" in l:
                nodes.append(l)

        desc = " ; ".join(nodes[:6]) if nodes else "diagramme"
        if edges:
            desc += " avec connexions : " + " ; ".join(edges[:4])

        prompt = (
            f"Diagramme pédagogique plat et clair sur fond blanc. "
            f"Contenu : {desc}. "
            f"Style : illustration plate, palette bleu #1F4E79 et orange #E67E22, "
            f"texte noir lisible, formes arrondies, flèches directionnelles, "
            f"sans ombres portées complexes, adapté pour un support de cours A4."
        )

        img_name = f"mermaid-{idx}.png"
        img_path = img_dir / img_name

        # Tenter de générer l'image via OpenCode
        try:
            from tools import generate_image  # type: ignore
            generate_image({
                "prompt": prompt,
                "path": str(img_path),
                "aspect": "16:9",
                "resolution": "1K",
            })
        except Exception:
            # Si generate_image n'est pas disponible, on laisse un placeholder
            pass

        if img_path.exists():
            return (
                f'<figure class="mermaid">\n'
                f'  <img src="{img_name}" alt="Schéma Mermaid {idx}">\n'
                f'  <figcaption>Schéma {idx} — {desc[:80]}</figcaption>\n'
                f'</figure>'
            )
        else:
            # Fallback : bloc de texte préformaté
            return (
                f'<div class="mermaid-fallback">\n'
                f'<pre>{mermaid_code}</pre>\n'
                f'<p><em>(Schéma Mermaid {idx} — image non générée, code source affiché)</em></p>\n'
                f'</div>'
            )

    return re.sub(r"```mermaid\n(.*?)\n```", replacer, html, flags=re.DOTALL)


def convert_callouts(html: str) -> str:
    """Convertit les encadrés > [!TYPE] en divs HTML avec classes CSS."""
    # Pattern : > [!TYPE] suivi de lignes > texte
    pattern = re.compile(
        r"^>\s*\[(!DEFINITION|!RETENIR|!ATTENTION|!EXEMPLE|!ASTUCE)\]\s*(.*)$\n"
        r"((?:^>\s*.*$\n)*)",
        re.MULTILINE,
    )

    def replacer(match):
        callout_type = match.group(1)
        first_line = match.group(2).strip()
        rest = match.group(3)

        # Extraire le texte des lignes >
        body_lines = []
        for line in rest.splitlines():
            line = line.strip()
            if line.startswith(">"):
                body_lines.append(line[1:].strip())
            elif line:
                body_lines.append(line)

        all_text = " ".join([first_line] + body_lines) if first_line else " ".join(body_lines)

        class_map = {
            "!DEFINITION": "box-definition",
            "!RETENIR": "box-retenir",
            "!ATTENTION": "box-attention",
            "!EXEMPLE": "box-exemple",
            "!ASTUCE": "box-astuce",
        }
        title_map = {
            "!DEFINITION": "Définition",
            "!RETENIR": "À retenir",
            "!ATTENTION": "Attention",
            "!EXEMPLE": "Exemple",
            "!ASTUCE": "Astuce",
        }

        css_class = class_map.get(callout_type, "box-definition")
        title = title_map.get(callout_type, "Encadré")

        return (
            f'<div class="box {css_class}">\n'
            f'<div class="box-title">{title}</div>\n'
            f'<p>{all_text}</p>\n'
            f'</div>'
        )

    return pattern.sub(replacer, html)


def convert_images(html: str, course_dir: Path, img_dir: Path):
    """Vérifie que les images référencées existent, sinon tente de les générer."""
    def replacer(match):
        alt = match.group(1)
        src = match.group(2)
        src_path = Path(src)

        # Si le chemin est relatif, chercher dans img_dir ou course_dir
        if not src_path.is_absolute():
            candidates = [
                img_dir / src,
                course_dir / src,
                PROJECT_ROOT / src,
            ]
            for c in candidates:
                if c.exists():
                    return match.group(0)  # déjà bon
            # Image manquante : tenter de la générer
            ILLUSTRATION_COUNTER[0] += 1
            idx = ILLUSTRATION_COUNTER[0]
            gen_name = f"illustration-{idx}.png"
            gen_path = img_dir / gen_name
            try:
                from tools import generate_image  # type: ignore
                generate_image({
                    "prompt": (
                        f"Illustration plate pédagogique sur fond blanc : {alt}. "
                        f"Style : illustration plate, palette bleu #1F4E79 et orange #E67E22, "
                        f"texte noir lisible, adapté pour un support de cours A4."
                    ),
                    "path": str(gen_path),
                    "aspect": "16:9",
                    "resolution": "1K",
                })
            except Exception:
                pass
            if gen_path.exists():
                return f'![{alt}]({gen_name})'
            return f'<p><em>(Image "{alt}" non disponible)</em></p>'
        return match.group(0)

    return re.compile(r"!\[([^\]]*)\]\(([^)]+)\)").sub(replacer, html)


def md_to_body_html(md_text: str, course_dir: Path, img_dir: Path) -> str:
    """Convertit le corps Markdown en HTML (sans les balises <html>/<head>)."""
    html = md_text

    # 1. Blocs Mermaid -> images
    html = convert_mermaid_blocks(html, course_dir, img_dir)

    # 2. Encadrés > [!TYPE]
    html = convert_callouts(html)

    # 3. Images
    html = convert_images(html, course_dir, img_dir)

    # 4. Titres
    html = re.sub(r"^# (.*?)$", r"<h1>\1</h1>", html, flags=re.MULTILINE)
    html = re.sub(r"^## (.*?)$", r"<h2>\1</h2>", html, flags=re.MULTILINE)
    html = re.sub(r"^### (.*?)$", r"<h3>\1</h3>", html, flags=re.MULTILINE)

    # 5. Listes à puces (- ou *)
    html = re.sub(r"^\- (.*?)$", r"<li>\1</li>", html, flags=re.MULTILINE)
    html = re.sub(r"^\* (.*?)$", r"<li>\1</li>", html, flags=re.MULTILINE)
    # Envelopper les blocs de <li> consécutifs dans <ul>
    html = re.sub(r"((?:<li>.*</li>\n?)+)", r"<ul>\1</ul>", html, flags=re.DOTALL)

    # 6. Listes numérotées (1. 2. ...)
    html = re.sub(r"^\d+\. (.*?)$", r"<li>\1</li>", html, flags=re.MULTILINE)
    html = re.sub(r"((?:<li>.*</li>\n?)+)", r"<ol>\1</ol>", html, flags=re.DOTALL)

    # 7. Tableaux Markdown simples
    lines = html.splitlines()
    out_lines = []
    in_table = False
    table_rows = []

    for line in lines:
        stripped = line.strip()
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
            # Émettre le tableau
            tbl = ['<table>']
            for i, row in enumerate(table_rows):
                tag = "th" if i == 0 else "td"
                cells_html = "".join(f"<{tag}>{c}</{tag}>" for c in row)
                tbl.append(f"<tr>{cells_html}</tr>")
            tbl.append("</table>")
            out_lines.append("\n".join(tbl))
            table_rows = []
            in_table = False

        out_lines.append(line)

    if in_table:
        tbl = ['<table>']
        for i, row in enumerate(table_rows):
            tag = "th" if i == 0 else "td"
            cells_html = "".join(f"<{tag}>{c}</{tag}>" for c in row)
            tbl.append(f"<tr>{cells_html}</tr>")
        tbl.append("</table>")
        out_lines.append("\n".join(tbl))

    html = "\n".join(out_lines)

    # 8. Paragraphes (lignes non vides non déjà en balise)
    lines = html.splitlines()
    out_lines = []
    for line in lines:
        stripped = line.strip()
        if stripped == "":
            out_lines.append("")
            continue
        if stripped.startswith("<") and stripped.endswith(">"):
            out_lines.append(line)
            continue
        # Ligne isolée -> paragraphe
        out_lines.append(f"<p>{stripped}</p>")

    html = "\n".join(out_lines)

    # 9. Gras et italique
    html = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", html)
    html = re.sub(r"\*(.+?)\*", r"<em>\1</em>", html)

    return html


# ---------------------------------------------------------------------------
# Génération HTML complète
# ---------------------------------------------------------------------------

def build_full_html(meta: dict, body_html: str, course_name: str) -> str:
    css = read_file(CSS_PATH)

    titre = meta.get("titre", course_name)
    sous_titre = meta.get("sous_titre", "")
    auteur = meta.get("auteur", "")
    niveau = meta.get("niveau", "")
    date = meta.get("date", "")

    # Sommaire automatique depuis les h1
    h1_titles = re.findall(r"<h1>(.*?)</h1>", body_html)
    toc_items = ""
    for i, t in enumerate(h1_titles, 1):
        anchor = slugify(t)
        toc_items += f'<li><a href="#{anchor}">{i}. {t}</a></li>\n'
        # Ajouter l'ancre sur le h1
        body_html = body_html.replace(
            f"<h1>{t}</h1>",
            f'<h1 id="{anchor}">{t}</h1>',
            1,
        )

    cover = f"""
<div class="cover">
  <h1>{titre}</h1>
  <div class="sub">{sous_titre}</div>
  <div class="meta">
    <p><strong>Niveau :</strong> {niveau}</p>
    <p><strong>Auteur :</strong> {auteur}</p>
    <p><strong>Date :</strong> {date}</p>
  </div>
</div>
"""

    toc = f"""
<div class="toc-page">
  <h2>Sommaire</h2>
  <div class="toc">
    <ul>
{toc_items}    </ul>
  </div>
</div>
"""

    full_html = f"""<!DOCTYPE html>
<html lang="fr">
<head>
  <meta charset="utf-8">
  <title>{titre}</title>
  <style>
{css}
  </style>
</head>
<body>
{cover}
{toc}
{body_html}
</body>
</html>
"""
    return full_html


# ---------------------------------------------------------------------------
# Conversion HTML -> PDF
# ---------------------------------------------------------------------------

def html_to_pdf(html_file: Path, pdf_file: Path) -> bool:
    """Convertit un fichier HTML en PDF via wkhtmltopdf."""
    if not WKHTMLTOPDF.exists():
        print(f"[ERREUR] wkhtmltopdf introuvable : {WKHTMLTOPDF}")
        return False

    try:
        result = subprocess.run(
            [
                str(WKHTMLTOPDF),
                "--page-size", "A4",
                "--margin-top", "22mm",
                "--margin-bottom", "22mm",
                "--margin-left", "18mm",
                "--margin-right", "18mm",
                "--encoding", "UTF-8",
                "--footer-center", "Page [page] / [topage]",
                "--footer-font-size", "8",
                "--footer-font-name", "Segoe UI",
                "--print-media-type",
                str(html_file),
                str(pdf_file),
            ],
            capture_output=True, text=True, timeout=120,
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


# ---------------------------------------------------------------------------
# Point d'entrée principal
# ---------------------------------------------------------------------------

def build_cours(md_path: str) -> bool:
    md_path = Path(md_path)
    if not md_path.exists():
        print(f"[ERREUR] Le fichier {md_path} n'existe pas.")
        return False

    # Lire et parser le Markdown
    md_text = read_file(md_path)
    meta, body = parse_front_matter(md_text)

    course_name = md_path.stem
    course_dir = md_path.parent
    img_dir = course_dir / "img"
    img_dir.mkdir(parents=True, exist_ok=True)

    # Convertir le corps en HTML
    body_html = md_to_body_html(body, course_dir, img_dir)

    # Construire le HTML complet
    full_html = build_full_html(meta, body_html, course_name)

    # Écrire le HTML intermédiaire
    html_out = course_dir / f"{course_name}.html"
    write_file(html_out, full_html)

    # Convertir en PDF
    pdf_out = course_dir / f"{course_name}.pdf"
    ok = html_to_pdf(html_out, pdf_out)

    if ok:
        print(f"\nCours généré : {pdf_out}")
        print(f"HTML intermédiaire : {html_out}")
        print(f"Images dans : {img_dir}")

    return ok


def main():
    if len(sys.argv) < 2:
        print("Usage : python scripts/build_cours.py <fichier.md>")
        print("Exemple : python scripts/build_cours.py cours/terminale/sequence-02/cours.md")
        sys.exit(1)

    ok = build_cours(sys.argv[1])
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
