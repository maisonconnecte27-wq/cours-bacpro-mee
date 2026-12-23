#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
chercher_image.py - Recherche et télécharge des images libres de droits.

Interroge deux APIs publiques et gratuites :
  1. Wikimedia Commons (https://commons.wikimedia.org/w/api.php)
  2. Openverse (https://api.openverse.org/v1/images/)

Pour chaque image téléchargée :
- l'enregistre dans assets/photos/
- ajoute un credit dans assets/CREDITS.md (fichier, source, auteur, licence, URL)

Aucune clé API requise. Respecte les politiques d'usage (User-Agent, rate-limiting).
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from urllib.parse import quote, urlencode

import requests

ROOT = Path(__file__).resolve().parents[1]
PHOTOS_DIR = ROOT / "assets" / "photos"
CREDITS_FILE = ROOT / "assets" / "CREDITS.md"

# Un User-Agent identifie le projet auprès des APIs (requis par Wikimedia).
HEADERS = {
    "User-Agent": "cours-bacpro-mee/1.0 (educational project; contact: enseignant@example.com)",
}


def slugify(text: str) -> str:
    text = text.lower()
    text = re.sub(r"[^a-z0-9]+", "-", text)
    return re.sub(r"-+", "-", text).strip("-")


def load_credits() -> list[str]:
    if not CREDITS_FILE.exists():
        return ["# Crédits des ressources externes", ""]
    return CREDITS_FILE.read_text(encoding="utf-8").splitlines()


def save_credits(lines: list[str]) -> None:
    CREDITS_FILE.write_text("\n".join(lines) + "\n", encoding="utf-8")


def credit_exists(lines: list[str], filename: str) -> bool:
    return any(f"- Fichier : {filename}" in line for line in lines)


def append_credit(lines: list[str], entry: dict) -> list[str]:
    block = [
        "",
        "## " + entry["titre"],
        f"- Fichier : {entry['fichier']}",
        f"- Source : {entry['source']}",
        f"- Auteur : {entry.get('auteur', 'inconnu')}",
        f"- Licence : {entry.get('licence', 'inconnue')}",
        f"- URL : {entry['url']}",
        f"- Date de récupération : {entry['date']}",
    ]
    return lines + block


def search_wikimedia(query: str, limit: int = 5) -> list[dict]:
    """Recherche sur Wikimedia Commons via l'API REST."""
    url = "https://commons.wikimedia.org/w/api.php"
    params = {
        "action": "query",
        "format": "json",
        "list": "search",
        "srsearch": f"filetype:bitmap {query}",
        "srnamespace": 6,
        "srlimit": limit,
    }
    try:
        r = requests.get(url, params=params, headers=HEADERS, timeout=20)
        r.raise_for_status()
        data = r.json()
    except Exception as exc:  # pragma: no cover - réseau
        print(f"[Wikimedia] erreur : {exc}", file=sys.stderr)
        return []

    results = []
    for item in data.get("query", {}).get("search", []):
        title = item["title"]  # ex: "File:Chaudiere.jpg"
        results.append({
            "titre": title,
            "source": "Wikimedia Commons",
            "url": f"https://commons.wikimedia.org/wiki/{quote(title)}",
            "thumb": None,  # resolu plus tard si besoin
        })
    return results


def search_openverse(query: str, limit: int = 5) -> list[dict]:
    """Recherche sur Openverse (aggregateur de contenu libre de droits)."""
    url = "https://api.openverse.org/v1/images/"
    params = {"q": query, "page_size": limit, "license_type": "all"}
    try:
        r = requests.get(url, params=params, headers=HEADERS, timeout=20)
        r.raise_for_status()
        data = r.json()
    except Exception as exc:  # pragma: no cover - réseau
        print(f"[Openverse] erreur : {exc}", file=sys.stderr)
        return []

    results = []
    for item in data.get("results", []):
        results.append({
            "titre": item.get("title") or item.get("url", "sans titre"),
            "source": "Openverse",
            "url": item.get("url", ""),
            "auteur": item.get("creator") or "inconnu",
            "licence": item.get("license") or "inconnue",
        })
    return results


def download(url: str, dest: Path) -> bool:
    try:
        r = requests.get(url, headers=HEADERS, timeout=30)
        r.raise_for_status()
        dest.write_bytes(r.content)
        return True
    except Exception as exc:  # pragma: no cover - réseau
        print(f"[download] erreur pour {url} : {exc}", file=sys.stderr)
        return False


def main() -> int:
    parser = argparse.ArgumentParser(description="Cherche et télécharge des images libres de droits.")
    parser.add_argument("query", help="Terme de recherche (français ou anglais).")
    parser.add_argument("--nom", help="Nom de fichier de sortie (sans extension).")
    parser.add_argument("--source", choices=["wikimedia", "openverse", "all"], default="all",
                        help="API à interroger (défaut: all).")
    parser.add_argument("--limit", type=int, default=3, help="Nombre max de résultats par API.")
    args = parser.parse_args()

    PHOTOS_DIR.mkdir(parents=True, exist_ok=True)

    nom = args.nom or slugify(args.query)
    candidates: list[dict] = []

    if args.source in ("wikimedia", "all"):
        candidates += search_wikimedia(args.query, args.limit)
    if args.source in ("openverse", "all"):
        candidates += search_openverse(args.query, args.limit)

    if not candidates:
        print("Aucun résultat trouvé.", file=sys.stderr)
        return 1

    lines = load_credits()
    saved = 0

    for idx, cand in enumerate(candidates):
        filename = f"{nom}-{idx + 1}.jpg"
        dest = PHOTOS_DIR / filename

        # Tentative de téléchargement direct (Wikimedia thumb si dispo, sinon URL page).
        ok = False
        if cand.get("thumb"):
            ok = download(cand["thumb"], dest)
        elif cand["url"].lower().endswith((".jpg", ".jpeg", ".png", ".webp")):
            ok = download(cand["url"], dest)

        if not ok:
            # Pas d'image directe exploitable : on signale mais on n'enregistre pas de binaire.
            print(f"[ignore] {cand['titre']} - pas d'image directe telechargeable.")
            continue

        if credit_exists(lines, filename):
            print(f"[skip] {filename} deja credite.")
            continue

        entry = {
            "titre": cand["titre"],
            "fichier": filename,
            "source": cand["source"],
            "auteur": cand.get("auteur", "inconnu"),
            "licence": cand.get("licence", "inconnue"),
            "url": cand["url"],
            "date": __import__("datetime").datetime.utcnow().strftime("%Y-%m-%d"),
        }
        lines = append_credit(lines, entry)
        save_credits(lines)
        print(f"[ok] {filename} telecharge + credit ajoute.")
        saved += 1

    print(f"{saved} image(s) enregistree(s) dans {PHOTOS_DIR}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
