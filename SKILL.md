---
name: brand-guidelines
description: "Application et gestion des chartes graphiques clients (couleurs, typographie, logo) sur tout type de livrable (PPTX, HTML, PDF, composants web). Utiliser quand un client a une identite visuelle definie et qu'il faut appliquer sa charte a un livrable, ou pour stocker et consulter les specifications de marque d'un client DigiHunt."
---

# Brand Guidelines

Stocker, consulter et appliquer les chartes graphiques clients sur tous les livrables DigiHunt. Ce skill couvre deux cas d'usage : (1) **référence** — consulter les specs d'une marque avant de créer un livrable, (2) **application** — appliquer programmatiquement une charte à un fichier existant (PPTX, HTML, CSS).

---

## STRUCTURE D'UNE CHARTE CLIENT

Chaque client DigiHunt dispose d'un fichier `brand.json` stocké dans `templates/clients/{nom_client}.json`. Ce fichier est la source de vérité pour toutes les décisions visuelles.

```json
{
  "client": "Nom du client",
  "project": "Nom du projet",
  "colors": {
    "primary":   "#1A1A2E",
    "secondary": "#16213E",
    "accent":    "#E94560",
    "light":     "#F5F5F5",
    "dark":      "#0F3460",
    "mid":       "#A8A8B3"
  },
  "typography": {
    "heading_font":    "Poppins",
    "body_font":       "Lora",
    "heading_fallback": "Arial",
    "body_fallback":   "Georgia"
  },
  "logo": {
    "path":      "/chemin/vers/logo.png",
    "width_cm":  4.0,
    "position":  "top-right"
  },
  "tone": "professionnel",
  "notes": "Notes spécifiques au client"
}
```

Le template vide est disponible dans `templates/brand_template.json`.

---

## CAS D'USAGE 1 : RÉFÉRENCE (avant de créer un livrable)

Avant de créer un livrable pour un client, lire son fichier `brand.json` et appliquer manuellement les specs :

- **Couleurs** : utiliser les valeurs hex directement dans le code CSS, les slides, ou les scripts Python
- **Typographie** : charger les polices via Google Fonts CDN ou les polices système disponibles
- **Ton** : adapter le copywriting au ton défini dans le fichier

---

## CAS D'USAGE 2 : APPLICATION AUTOMATIQUE SUR PPTX

Pour appliquer une charte à un fichier PPTX existant :

### Créer un fichier brand.json pour un nouveau client

```bash
python skills/brand-guidelines/scripts/apply_brand.py \
  --create-template \
  --output /home/ubuntu/skills/brand-guidelines/templates/clients/nom_client.json
```

### Appliquer la charte à une présentation

```bash
python skills/brand-guidelines/scripts/apply_brand.py \
  --brand /home/ubuntu/skills/brand-guidelines/templates/clients/nom_client.json \
  --input /chemin/presentation_source.pptx \
  --output /chemin/presentation_brandee.pptx
```

Le script applique automatiquement :
- La police `heading_font` aux titres (24pt et plus)
- La police `body_font` au corps de texte
- Les couleurs d'accent aux formes non-texte (rotation entre `accent`, `secondary`, `dark`)
- Fallback automatique sur Arial/Georgia si les polices custom ne sont pas disponibles

---

## CAS D'USAGE 3 : APPLICATION SUR HTML/CSS

Pour les livrables web, générer les variables CSS directement depuis le brand.json :

```python
import json

with open("/home/ubuntu/skills/brand-guidelines/templates/clients/nom_client.json") as f:
    brand = json.load(f)

c = brand["colors"]
t = brand["typography"]

css_vars = f"""
:root {{
  --color-primary:   {c['primary']};
  --color-secondary: {c['secondary']};
  --color-accent:    {c['accent']};
  --color-light:     {c['light']};
  --color-dark:      {c['dark']};
  --color-mid:       {c['mid']};
  --font-heading:    '{t['heading_font']}', {t['heading_fallback']}, sans-serif;
  --font-body:       '{t['body_font']}', {t['body_fallback']}, serif;
}}
"""
print(css_vars)
```

---

## GESTION DES CLIENTS

Les fichiers de charte sont stockés dans `templates/clients/`. Nommer les fichiers avec le slug du client en minuscules, sans espaces ni accents (ex: `staff-sante.json`, `digihunt.json`).

Pour lister les clients existants :

```bash
ls /home/ubuntu/skills/brand-guidelines/templates/clients/
```

---

## INTÉGRATION AVEC LES AUTRES SKILLS

- **frontend-design** : lire le brand.json avant de coder pour injecter les variables CSS
- **canvas-design** : utiliser les couleurs et polices du brand.json dans les scripts Pillow
- **client-discovery-digihunt** : le Brief de Synthèse alimente le brand.json après la découverte client
