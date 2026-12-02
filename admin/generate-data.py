# -*- coding: utf-8 -*-
"""Régénère tools.json / tools.js / catalogue.json / catalogue.js depuis
le fichier « Parc applications.html » (DATA.apps).

Usage : python admin/generate-data.py [chemin/vers/Parc applications.html]
"""
import html
import json
import os
import sys

SRC = sys.argv[1] if len(sys.argv) > 1 else r"C:\Users\mmahj\OneDrive\Bureau\Parc applications.html"
OUT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

with open(SRC, encoding="utf-8", errors="ignore") as fh:
    raw = fh.read()
start = raw.index("const DATA = ") + len("const DATA = ")
data, _ = json.JSONDecoder().raw_decode(raw[start:])
apps = data["apps"]


def clean(value):
    if not value:
        return ""
    return " ".join(html.unescape(str(value)).replace("\u00a0", " ").split())


def pick(name):
    matches = [a for a in apps if a["name"].lower() == name.lower()]
    with_deploy = [
        a for a in matches
        if any((d.get("probe") or {}).get("code") == 200 for d in (a.get("deploys") or []))
    ]
    app = with_deploy[0] if with_deploy else (matches[0] if matches else None)
    if not app:
        return None, None
    deploys = [
        d for d in (app.get("deploys") or [])
        if (d.get("probe") or {}).get("code") == 200
    ]
    if deploys and name.lower() == "visi-orob":
        deploys.sort(key=lambda d: 0 if d.get("host") == "GitHub Pages" else 1)
    return app, (deploys[0] if deploys else None)


# clé du fichier, titre affiché, résumé FR, résumé EN, point fort, tags, catégorie
CURATED = [
    ("Visi-orob", "Visi-orob", "Consultez les procès-verbaux du contrôle sanitaire de l'eau potable par commune.", "Browse drinking-water health-control reports by municipality.", "Eau potable · PV par commune", ["eau", "données", "santé publique"], "Données & outils"),
    ("agrinfo", "AGRINFO", "Veille automatique des dernières actualités de la politique agricole et alimentaire de l'UE (AGRINFO.eu).", "Automatic monitoring of the latest EU agri-food policy updates from AGRINFO.eu.", "Veille UE · articles et publications", ["veille", "UE", "agriculture"], "Veille réglementaire"),
    ("powerppwr", "powerPPWR", "Moteur de conformité au règlement PPWR (UE) 2025/40 et générateur de déclaration de conformité (Annexe VII), bilingue FR/EN.", "PPWR (EU) 2025/40 compliance engine and Annex VII declaration generator, bilingual FR/EN.", "Conformité emballages · déclaration officielle", ["PPWR", "emballages", "conformité"], "Emballages & PPWR"),
    ("rappelconso", "RappelConso", "Explorez plus de 13 000 fiches de rappel alimentaire : graphiques, analyses statistiques et recherche interactive.", "Explore 13,000+ food recall records with charts, statistical analysis and interactive search.", "13 000+ rappels · chi², Pareto, export PDF", ["rappels", "données", "veille"], "Veille réglementaire"),
    ("foodriskintel", "Food Risk Intelligence", "Veille sur la fraude et les non-conformités des matières premières, croisée avec les rapports IFS Trend Risk et le FFN, pour les entreprises certifiées IFS.", "Fraud and non-conformity monitoring of raw materials, cross-referencing IFS Trend Risk reports and the FFN for IFS-certified companies.", "Fraude & matières premières · IFS Trend Risk", ["fraude", "matières premières", "IFS"], "Veille réglementaire"),
    ("VISI-INSPECT", "VISI-INSPECT", "Checklists d'inspection chargeables en Excel pour le contrôle sur site.", "Excel-loadable inspection checklists for on-site controls.", "Checklists Excel · inspection terrain", ["inspection", "checklist", "Excel"], "Inspection & contrôle"),
    ("visichecklab", "VisiCheckLab", "Pré-vérification assistée par IA des étiquettes alimentaires en France et dans l'UE.", "AI-assisted pre-check of food labels in France and the EU.", "Étiquetage · intelligence artificielle", ["étiquetage", "IA", "inspection"], "Inspection & contrôle"),
    ("fsscv7", "FSSC 22000 V7 Checklist", "Checklist interactive d'évaluation FSSC 22000 version 7 (PWA).", "Interactive FSSC 22000 Version 7 evaluation checklist (PWA).", "FSSC 22000 V7 · évaluation interactive", ["FSSC", "audit", "checklist"], "Audit & certification"),
    ("guideifsv8-visipilot", "Guide IFS Food v8", "Guide interactif de l'IFS Food version 8 pour préparer et conduire l'audit.", "Interactive IFS Food v8 guide to prepare and conduct audits.", "IFS Food v8 · guide interactif", ["IFS", "audit", "guide"], "Audit & certification"),
    ("oiv-navigator", "OIV Navigator", "Explorateur du corpus documentaire OIV et de son articulation avec la réglementation européenne (81 fiches).", "Explorer of the OIV documentary corpus and its links with EU regulation (81 records).", "OIV · 81 fiches · simulateur de chai", ["OIV", "réglementaire", "données"], "Données & outils"),
    ("mcdeau", "MCDE³D", "Lecteur 3D interactif du guide DGS 2025 sur les matériaux au contact de l'eau.", "Interactive 3D reader of the 2025 DGS guide on materials in contact with drinking water.", "Contact eau · guide 3D", ["eau", "matériaux", "3D"], "Emballages & PPWR"),
    ("simpldoc", "SimpleDoc", "Analyse de lisibilité en français des textes réglementaires, normes et procédures — sans IA.", "French readability analysis of regulatory texts, standards and procedures — no AI required.", "Lisibilité · réglementaire · local", ["réglementaire", "lisibilité", "outil"], "Données & outils"),
    ("palcodex", "PalCodex", "Dossier de validation d'étiquetage des allergènes selon l'Union européenne et le Codex Alimentarius.", "Allergen labelling validation dossier based on EU and Codex rules.", "Allergènes · UE + Codex", ["allergènes", "inspection", "Codex"], "Inspection & contrôle"),
    ("DESIGNHYGIENE", "Design Hygiène", "Évaluation de l'hygiène de conception d'un équipement pour l'IAA selon EHEDG / 3-A.", "Hygienic design assessment of food-processing equipment per EHEDG / 3-A.", "Hygiène de conception · EHEDG/3-A", ["hygiène", "conception", "EHEDG"], "Hygiène & HACCP"),
    ("fsc3d", "FSC3D — Quiz 3D", "Quiz 3D sur la culture de sécurité alimentaire (Food Safety Culture).", "3D quiz on food safety culture.", "Culture sécurité · quiz 3D", ["formation", "culture", "quiz"], "Formation"),
    ("brcgsv9", "BRCGS V9 Navigator", "Navigateur interactif du référentiel BRCGS Food Safety Issue 9.", "Interactive navigator for BRCGS Food Safety Issue 9.", "BRCGS Issue 9 · navigateur", ["BRCGS", "audit", "guide"], "Audit & certification"),
    ("SIMPLE_GUIDE_METRO", "DGCCRF MetroGuide", "Outils d'aide à l'application du guide métrologique DGCCRF 2014 pour les préemballages.", "Tools to apply the DGCCRF 2014 metrology guide for prepacked products.", "Métrologie · DGCCRF 2014", ["métrologie", "DGCCRF", "outil"], "Hygiène & HACCP"),
    ("efsa-riskemergent", "EFSA — Risques émergents", "Suivi des projets de l'EFSA sur les risques émergents et la fraude alimentaire.", "Tracking of EFSA projects on emerging risks and food fraud.", "EFSA · risques émergents", ["EFSA", "veille", "fraude"], "Veille réglementaire"),
    ("famiqs-v6rv4", "FAMI-QS V6 Rev4", "Guide bilingue FAMI-QS version 6 révision 4.", "Bilingual FAMI-QS Version 6 Rev 4 guide.", "FAMI-QS V6 Rev4 · bilingue", ["FAMI-QS", "guide", "audit"], "Audit & certification"),
    ("dis-iso22002026", "ISO 22000 éd. 3", "Présentation interactive de l'ISO 22000 édition 3 et de la révision 2026.", "Interactive presentation of ISO 22000 edition 3 and the 2026 revision.", "ISO 22000 éd.3 · révision 2026", ["ISO 22000", "audit", "guide"], "Audit & certification"),
    ("ssafe-foodfraude", "SSAFE Food Fraud VACCP", "Outil interactif d'évaluation de vulnérabilité à la fraude alimentaire VACCP (SSAFE), FR/EN.", "Interactive SSAFE VACCP food fraud vulnerability assessment tool (FR/EN).", "VACCP · évaluation fraude", ["fraude", "VACCP", "SSAFE"], "Veille réglementaire"),
    ("gemba-aioui", "Gemba Walk Inspector Pro", "Application de Gemba Walk pour l'amélioration continue sur le terrain (version Pro).", "Gemba Walk app for continuous improvement on the shop floor (Pro version).", "Gemba Walk · amélioration continue", ["Gemba", "hygiène", "amélioration"], "Hygiène & HACCP"),
    ("regleau", "Obligations Eau", "Référentiel des obligations en matière d'eau pour les industries agroalimentaires.", "Reference guide to water obligations for the food industry.", "Eau · obligations réglementaires", ["eau", "réglementaire", "veille"], "Veille réglementaire"),
    ("miel-juin26", "Directive 2024/1438", "Outils interactifs sur les changements apportés par la directive (UE) 2024/1438 (miel, jus de fruits, confitures).", "Interactive tools on changes introduced by Directive (EU) 2024/1438 (honey, fruit juices, jams).", "Directive 2024/1438 · miel & confitures", ["réglementaire", "étiquetage", "outil"], "Veille réglementaire"),
]

CATEGORY_LABELS = {
    "code": "Code & outils", "audit": "Audit & certification", "hygiene": "Hygiène & HACCP",
    "perso": "Personnel", "veille": "Veille réglementaire", "interne": "Interne",
    "inspection": "Inspection & contrôle", "data": "Données & outils",
    "ppwr": "Emballages & PPWR", "ia": "Intelligence artificielle",
    "formation": "Formation", "autre": "Divers", "fournisseurs": "Fournisseurs",
}

tools = []
for day, (key, title, fr, en, highlight, tags, category) in enumerate(CURATED, 1):
    app, deploy = pick(key)
    if not app or not deploy:
        raise RuntimeError("Outil introuvable ou hors ligne : " + key)
    tools.append({
        "day": day,
        "title": title,
        "repo": (app.get("repo") or {}).get("full") or None,
        "demo": deploy["url"],
        "host": deploy.get("host"),
        "category": category,
        "summary_fr": fr,
        "summary_en": en,
        "highlight": highlight,
        "tags": tags,
        "screenshot": "asset/previews/preview-%02d.jpg" % day,
    })

catalogue = []
seen = set()
for app in apps:
    deploys = [
        d for d in (app.get("deploys") or [])
        if (d.get("probe") or {}).get("code") == 200
    ]
    if not deploys:
        continue
    if app.get("action") in ("Retirer du public", "Hors périmètre"):
        continue
    if app.get("cat") in ("perso", "interne"):
        continue
    if "inactif" in (app.get("flags") or []) or "hors_ligne" in (app.get("flags") or []):
        continue
    key = app["name"].lower()
    if key in seen:
        continue
    seen.add(key)
    deploy = deploys[0]
    probe = deploy.get("probe") or {}
    title = clean(probe.get("title"))
    if not title or "login" in title.lower() or title.lower().startswith("my google ai studio"):
        title = clean((app.get("repo") or {}).get("desc")) or app["name"]
    description = clean(probe.get("desc"))
    catalogue.append({
        "name": app["name"],
        "title": title[:110],
        "repo": (app.get("repo") or {}).get("full") or None,
        "demo": deploy["url"],
        "host": deploy.get("host"),
        "category": CATEGORY_LABELS.get(app.get("cat"), "Divers"),
        "summary": description[:220] or title[:180],
    })

for filename, payload, variable in (
    ("tools.json", tools, None),
    ("tools.js", tools, "TOOLS"),
    ("catalogue.json", catalogue, None),
    ("catalogue.js", catalogue, "CATALOGUE"),
):
    path = os.path.join(OUT, filename)
    with open(path, "w", encoding="utf-8") as fh:
        if variable is None:
            fh.write(json.dumps(payload, ensure_ascii=False, indent=2) + "\n")
        else:
            fh.write("window.%s = %s;\n" % (
                variable, json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
            ))
    print("ECRIT", filename, len(payload))
