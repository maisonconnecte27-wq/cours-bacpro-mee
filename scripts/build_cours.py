#!/usr/bin/env python3
# scripts/build_cours.py
# Convertit un fichier Markdown (avec en-tête YAML) en PDF A4 soigné.
# Pipeline : Markdown -> Mermaid (images) -> HTML (CSS cours.css) -> PDF (wkhtmltopdf)
#
# Usage : python scripts/build_cours.py cours/<nom>/<nom>.md
#
# Dépendances : python (stdlib), markdown, pyyaml, wkhtmltopdf, mermaid-cli (mmdc)
#               generate_image (outil OpenCode) pour les illustrations manquantes (fallback Mermaid)

import os
os.environ.setdefault("WEASYPRINT_DLL_DIRECTORIES", r"C:\msys64\ucrt64\bin")
os.environ["PATH"] = os.pathsep.join(
    p for p in os.environ["PATH"].split(os.pathsep) if "Tesseract" not in p
)

import re
import sys
import subprocess
from pathlib import Path

import yaml
import markdown

# ---------------------------------------------------------------------------
# Chemins
# ---------------------------------------------------------------------------
PROJECT_ROOT = Path(__file__).resolve().parent.parent
CSS_PATH = PROJECT_ROOT / "assets" / "cours.css"
WKHTMLTOPDF = Path(r"C:\Program Files\wkhtmltopdf\bin\wkhtmltopdf.exe")
MMDC = Path(r"C:\Users\steph\AppData\Roaming\npm\mmdc.CMD")

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def read_file(p: Path) -> str:
    return p.read_text(encoding="utf-8")


def write_file(p: Path, content: str) -> None:
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content, encoding="utf-8")


def parse_front_matter(text: str):
    """Extrait le front-matter YAML (--- ... ---) avec pyyaml et retourne (meta, body)."""
    meta = {}
    body = text
    m = re.match(r"^---\s*\n(.*?)\n---\s*\n", text, re.DOTALL)
    if m:
        try:
            meta = yaml.safe_load(m.group(1)) or {}
        except yaml.YAMLError:
            meta = {}
        body = text[m.end():]
    return meta, body


def slugify(text: str) -> str:
    """Crée un nom de fichier sûr à partir d'un titre."""
    s = re.sub(r"[^\w\s-]", "", text).strip().lower()
    return re.sub(r"[-\s]+", "-", s)


# ---------------------------------------------------------------------------
# Conversions Markdown -> HTML
# ---------------------------------------------------------------------------

MERMAID_BLOCKS = {}   # index -> code mermaid
MERMAID_COUNTER = [0]
ILLUSTRATION_COUNTER = [0]


def protect_mermaid_blocks(text: str) -> str:
    """Remplace chaque bloc ```mermaid ... ``` par un marqueur HTML temporaire.
    Le code mermaid est stocké dans MERMAID_BLOCKS pour traitement ultérieur."""
    def replacer(match):
        mermaid_code = match.group(1).strip()
        MERMAID_COUNTER[0] += 1
        idx = MERMAID_COUNTER[0]
        MERMAID_BLOCKS[idx] = mermaid_code
        return f'\n<!-- MERMAID-{idx} -->\n'
    return re.sub(r"```mermaid\n(.*?)\n```", replacer, text, flags=re.DOTALL)


CALLOUT_BLOCKS = {}   # index -> (type, texte)
CALLOUT_COUNTER = [0]


def protect_callouts(text: str) -> str:
    """Remplace les encadrés > [!TYPE] par des marqueurs HTML temporaires.
    Les données sont stockées dans CALLOUT_BLOCKS pour traitement ultérieur."""
    pattern = re.compile(
        r"^>\s*\\[(!DEFINITION|!RETENIR|!ATTENTION|!EXEMPLE|!ASTUCE)\\]\\s*(.*)$\n"
        r"((?:^>\\s*.*$\n)*)",
        re.MULTILINE,
    )

    def replacer(match):
        callout_type = match.group(1)
        first_line = match.group(2).strip()
        rest = match.group(3)

        body_lines = []
        for line in rest.splitlines():
            line = line.strip()
            if line.startswith(">"):
                body_lines.append(line[1:].strip())
            elif line:
                body_lines.append(line)

        all_text = " ".join([first_line] + body_lines) if first_line else " ".join(body_lines)
        CALLOUT_COUNTER[0] += 1
        idx = CALLOUT_COUNTER[0]
        CALLOUT_BLOCKS[idx] = (callout_type, all_text)
        return f'\n<!-- CALLOUT-{idx} -->\n'

    return pattern.sub(replacer, text)


def restore_mermaid_blocks(html: str, course_dir: Path, img_dir: Path) -> str:
    """Remplace les marqueurs <!-- MERMAID-N --> par des images générées."""
    def replacer(match):
        idx = int(match.group(1))
        mermaid_code = MERMAID_BLOCKS.get(idx, "")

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

        # Générer le schéma avec Mermaid CLI (mmdc) -> PNG
        try:
            result = subprocess.run(
                [
                    str(MMDC),
                    "-i", "-",  # lire le code sur stdin
                    "-o", str(img_path),
                    "-t", "default",
                    "-b", "white",
                    "-w", "1200",
                ],
                input=mermaid_code,
                text=True,
                capture_output=True,
                timeout=60,
            )
            if result.returncode != 0:
                print(f"[AVERTISSEMENT] mmdc a échoué pour le schéma {idx} : {result.stderr.strip()}")
        except Exception as e:
            print(f"[AVERTISSEMENT] mmdc indisponible pour le schéma {idx} : {e}")

        if img_path.exists():
            return (
                f'\n<figure class="mermaid">\n'
                f'  <img src="{img_name}" alt="Schéma Mermaid {idx}">\n'
                f'  <figcaption>Schéma {idx} — {desc[:80]}</figcaption>\n'
                f'</figure>\n'
            )
        else:
            # Fallback : essayer generate_image (OpenCode)
            try:
                from tools import generate_image  # type: ignore
                generate_image({
                    "prompt": prompt,
                    "path": str(img_path),
                    "aspect": "16:9",
                    "resolution": "1K",
                })
            except Exception:
                pass

            if img_path.exists():
                return (
                    f'\n<figure class="mermaid">\n'
                    f'  <img src="{img_name}" alt="Schéma Mermaid {idx}">\n'
                    f'  <figcaption>Schéma {idx} — {desc[:80]}</figcaption>\n'
                    f'</figure>\n'
                )
            return (
                f'\n<div class="mermaid-fallback">\n'
                f'<pre>{mermaid_code}</pre>\n'
                f'<p><em>(Schéma Mermaid {idx} — image non générée, code source affiché)</em></p>\n'
                f'</div>\n'
            )

    return re.sub(r"<!-- MERMAID-(\\d+) -->", replacer, html)


def restore_callouts(html: str) -> str:
    """Remplace les marqueurs <!-- CALLOUT-N --> par des divs HTML stylisées."""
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

    def replacer(match):
        idx = int(match.group(1))
        callout_type, all_text = CALLOUT_BLOCKS.get(idx, ("!DEFINITION", ""))
        css_class = class_map.get(callout_type, "box-definition")
        title = title_map.get(callout_type, "Encadré")
        return (
            f'\n<div class="box {css_class}">\n'
            f'<div class="box-title">{title}</div>\n'
            f'<p>{all_text}</p>\n'
            f'</div>\n'
        )

    return re.sub(r"<!-- CALLOUT-(\\d+) -->", replacer, html)


def check_and_generate_images(html: str, course_dir: Path, img_dir: Path) -> str:
    """Vérifie que les images ![alt](src) existent, sinon tente de les générer."""
    def replacer(match):
        alt = match.group(1)
        src = match.group(2)
        src_path = Path(src)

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

    return re.compile(r"!\\[([^\\]]*)\\]\\(([^)]+)\\)").sub(replacer, html)


def md_to_body_html(md_text: str, course_dir: Path, img_dir: Path) -> str:
    """Convertit le corps Markdown en HTML (sans les balises <html>/<head>).

    Ordre de traitement :
    1. Protéger les blocs Mermaid (marqueurs)
    2. Protéger les encadrés > [!TYPE] (marqueurs)
    3. Convertir le reste avec la bibliothèque markdown
    4. Restaurer les blocs Mermaid (génération d'images)
    5. Restaurer les encadrés (divs HTML)
    6. Vérifier/générer les images référencées
    """
    html = md_text

    # 1. Protéger les blocs Mermaid
    html = protect_mermaid_blocks(html)

    # 2. Protéger les encadrés > [!TYPE]
    html = protect_callouts(html)

    # 3. Convertir le Markdown restant en HTML (bibliothèque markdown)
    html = markdown.markdown(html, extensions=["tables", "fenced_code", "attr_list"])

    # 4. Restaurer les blocs Mermaid -> images
    html = restore_mermaid_blocks(html, course_dir, img_dir)

    # 5. Restaurer les encadrés -> divs HTML
    html = restore_callouts(html)

    # 6. Vérifier/générer les images référencées
    html = check_and_generate_images(html, course_dir, img_dir)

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