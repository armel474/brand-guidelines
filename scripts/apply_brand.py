#!/usr/bin/env python3
"""
apply_brand.py — Applique une charte graphique client à un fichier PPTX.

Usage:
    python apply_brand.py --brand /chemin/brand.json --input /chemin/presentation.pptx --output /chemin/branded.pptx
    python apply_brand.py --create-template --output /chemin/brand.json

Ce script lit un fichier JSON de charte graphique (brand.json) et applique
les couleurs et la typographie à toutes les slides d'un fichier PPTX.
"""

import argparse
import json
import sys
from pathlib import Path

BRAND_TEMPLATE = {
    "client": "Nom du client",
    "colors": {
        "primary": "#1A1A2E",
        "secondary": "#16213E",
        "accent": "#E94560",
        "light": "#F5F5F5",
        "dark": "#0F3460",
        "mid": "#A8A8B3"
    },
    "typography": {
        "heading_font": "Poppins",
        "body_font": "Lora",
        "heading_fallback": "Arial",
        "body_fallback": "Georgia"
    },
    "logo": {
        "path": "",
        "width_cm": 4.0,
        "position": "top-right"
    }
}


def create_template(output_path: str):
    """Crée un fichier JSON de charte graphique vide à remplir."""
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    with open(output, "w", encoding="utf-8") as f:
        json.dump(BRAND_TEMPLATE, f, indent=2, ensure_ascii=False)
    print(f"Template de charte créé : {output.resolve()}")
    print("Remplissez les valeurs puis relancez avec --brand et --input.")


def load_brand(brand_path: str) -> dict:
    """Charge et valide un fichier JSON de charte graphique."""
    path = Path(brand_path)
    if not path.exists():
        print(f"Fichier de charte introuvable : {path}", file=sys.stderr)
        sys.exit(1)
    with open(path, encoding="utf-8") as f:
        brand = json.load(f)
    required = ["colors", "typography"]
    for key in required:
        if key not in brand:
            print(f"Clé manquante dans brand.json : '{key}'", file=sys.stderr)
            sys.exit(1)
    return brand


def hex_to_rgb(hex_color: str):
    """Convertit une couleur hex (#RRGGBB) en tuple RGB."""
    hex_color = hex_color.lstrip("#")
    return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))


def apply_brand_to_pptx(brand: dict, input_path: str, output_path: str):
    """Applique la charte graphique à un fichier PPTX."""
    try:
        from pptx import Presentation
        from pptx.util import Pt
        from pptx.dml.color import RGBColor
    except ImportError:
        print("python-pptx non installé. Exécutez : sudo pip3 install python-pptx", file=sys.stderr)
        sys.exit(1)

    prs = Presentation(input_path)
    colors = brand["colors"]
    typo = brand["typography"]

    primary_rgb = RGBColor(*hex_to_rgb(colors["primary"]))
    accent_rgb = RGBColor(*hex_to_rgb(colors["accent"]))
    light_rgb = RGBColor(*hex_to_rgb(colors["light"]))

    accent_cycle = [
        RGBColor(*hex_to_rgb(colors.get("accent", "#E94560"))),
        RGBColor(*hex_to_rgb(colors.get("secondary", "#16213E"))),
        RGBColor(*hex_to_rgb(colors.get("dark", "#0F3460"))),
    ]
    shape_idx = 0

    for slide in prs.slides:
        for shape in slide.shapes:
            # Appliquer la typographie aux zones de texte
            if shape.has_text_frame:
                for para in shape.text_frame.paragraphs:
                    for run in para.runs:
                        if run.font.size and run.font.size >= Pt(24):
                            run.font.name = typo.get("heading_font", "Poppins")
                            run.font.color.rgb = primary_rgb
                        else:
                            run.font.name = typo.get("body_font", "Lora")
                            run.font.color.rgb = primary_rgb

            # Appliquer les couleurs d'accent aux formes non-texte
            elif hasattr(shape, "fill"):
                try:
                    shape.fill.solid()
                    shape.fill.fore_color.rgb = accent_cycle[shape_idx % len(accent_cycle)]
                    shape_idx += 1
                except Exception:
                    pass

    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(output))
    print(f"Présentation brandée sauvegardée : {output.resolve()}")


def main():
    parser = argparse.ArgumentParser(
        description="Applique une charte graphique client à un fichier PPTX."
    )
    parser.add_argument("--brand", "-b", help="Chemin vers le fichier brand.json")
    parser.add_argument("--input", "-i", help="Fichier PPTX source")
    parser.add_argument("--output", "-o", help="Fichier PPTX de sortie ou chemin du template JSON")
    parser.add_argument("--create-template", action="store_true",
                        help="Créer un fichier brand.json vide à remplir")

    args = parser.parse_args()

    if args.create_template:
        if not args.output:
            print("Spécifiez --output pour le chemin du fichier JSON à créer.", file=sys.stderr)
            sys.exit(1)
        create_template(args.output)
        return

    if not args.brand or not args.input or not args.output:
        parser.print_help()
        sys.exit(0)

    brand = load_brand(args.brand)
    apply_brand_to_pptx(brand, args.input, args.output)


if __name__ == "__main__":
    main()
