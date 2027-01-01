"""Vérifie les trois documents Word du guide « cahier des charges » (outils/modeles_docx.py).
    ~/.local/bin/uv run --no-project --with python-docx python outils/test_modeles_docx.py
SABOTAGE=1 : chaque défaut connu est introduit dans une copie en mémoire, et doit être vu ; code 1 si l'un passe inaperçu OU si les fichiers ont un défaut."""
import importlib.util, io, os, re, sys, tempfile, zipfile
from docx import Document
ICI = os.path.dirname(os.path.abspath(__file__)); sys.argv = sys.argv[:1]
spec = importlib.util.spec_from_file_location('modeles_docx', os.path.join(ICI, 'modeles_docx.py')); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
DOSSIER = os.path.join(ICI, '..', 'site', m.DOSSIER); PAGE = open(os.path.join(DOSSIER, 'index.html'), encoding='utf-8').read().replace('&nbsp;', ' ')
TITRES = [f'{n}. {t}' for n, (_, t, _, _) in enumerate(m.PLAN, 1)]
INDICES = [m.typo(i) for _, _, _, f in m.PLAN if f[0] == 'fiche' for _, i in f[1]]


def defauts(nom, doc):
    d, exemple = [], m.FICHIERS[nom] is not None
    texte = '\n'.join([p.text for p in doc.paragraphs] + [c.text for t in doc.tables for r in t.rows for c in r.cells])
    if [p.text.replace('\u00a0', ' ') for p in doc.paragraphs if p.style.name == 'Heading 1'] != TITRES: d.append('rubriques différentes du plan')
    if len(doc.tables) != len(m.PLAN): d.append('un tableau par rubrique attendu')
    for motif, raison in ((r'\b(MAD|DH|dirhams?|euros?)\b|€', 'montant ou devise'), (r'\bconformes?\b|certifiée?s?', 'conformité promise'), (r'ShopyClair|Atlasya|Joutia', 'nom réel'), (r'[\w.]+@[\w.]+|\+212|\b0[5-7]\d{8}\b', 'coordonnées réelles'), (r' [:;?!]', 'espace insécable manquante')):
        if re.search(motif, texte, re.I): d.append(raison)
    if exemple:
        if 'fictive' not in texte or 'inventés' not in texte: d.append('exemple non signalé comme fictif')
        if any(i in texte for i in INDICES): d.append('indication du modèle restée dans un exemple')
        if any(not c.text.strip() for t in doc.tables[:-1] for r in t.rows for c in r.cells): d.append('case vide dans un exemple')
        if any(r.cells[2].text not in (m.P1, m.P2, m.P3) for t in (doc.tables[4], doc.tables[5]) for r in t.rows[1:]): d.append('priorité inconnue')
    elif not all(i in texte for i in INDICES): d.append('indication absente du modèle')
    if not all(r._tr.trPr is not None and r._tr.trPr.find(m.qn('w:cantSplit')) is not None for t in doc.tables for r in t.rows): d.append('ligne coupée entre deux pages')
    if doc.core_properties.author != 'Legantis': d.append('auteur du fichier')
    return d


def fichiers():
    d = []
    with tempfile.TemporaryDirectory() as tmp:
        for nom, ex in m.FICHIERS.items():
            m.enregistrer(m.document(ex), os.path.join(tmp, nom)); publie = open(os.path.join(DOSSIER, nom), 'rb').read()
            if publie != open(os.path.join(tmp, nom), 'rb').read(): d.append(f'{nom} : différent du générateur')
            if zipfile.ZipFile(io.BytesIO(publie)).testzip(): d.append(f'{nom} : archive abîmée')
            ko = re.findall(rf'href="{nom}" download>[^<]*\(Word, (\d+) Ko\)', PAGE)
            if ko != [str(round(len(publie) / 1000))]: d.append(f'{nom} : taille annoncée {ko}, réelle {len(publie)} octets')
    return d


def casser(nom, geste):
    doc = Document(os.path.join(DOSSIER, nom)); geste(doc); return defauts(nom, doc)


def texte(cel, t): cel.paragraphs[0].runs[0].text = t
MOD, WEB, APP = m.FICHIERS
SABOTAGES = [('rubrique renommée', WEB, lambda d: setattr(next(p for p in d.paragraphs if p.style.name == 'Heading 1').runs[0], 'text', '1. Autre'), 'rubriques différentes'),
    ('montant ajouté', APP, lambda d: texte(d.tables[1].rows[0].cells[1], 'Budget : 20 000 MAD'), 'montant'), ('conformité promise', MOD, lambda d: d.add_paragraph('Modèle conforme à la loi'), 'conformité'),
    ('client réel nommé', WEB, lambda d: d.add_paragraph('Comme ShopyClair'), 'nom réel'), ('téléphone réel', APP, lambda d: d.add_paragraph('0612345678'), 'coordonnées'),
    ('espace simple avant deux-points', MOD, lambda d: d.add_paragraph('Projet : site'), 'insécable'), ('case vidée', APP, lambda d: texte(d.tables[4].rows[1].cells[1], ''), 'case vide'),
    ('indication oubliée dans un exemple', WEB, lambda d: d.add_paragraph(INDICES[0]), 'indication du modèle'), ('indication retirée du modèle', MOD, lambda d: texte(d.tables[0].rows[0].cells[1], ''), 'indication absente'),
    ('priorité inventée', WEB, lambda d: texte(d.tables[5].rows[1].cells[2], 'Urgent'), 'priorité'), ('mention fictive effacée', APP, lambda d: texte(d.tables[0].rows[0].cells[1], 'Salle Exemple'), 'non signalé comme fictif'),
    ('auteur changé', MOD, lambda d: setattr(d.core_properties, 'author', 'Quelqu\'un'), 'auteur')]
echecs = fichiers() + [f'{n} : {x}' for n in m.FICHIERS for x in defauts(n, Document(os.path.join(DOSSIER, n)))]
if os.environ.get('SABOTAGE'):
    vus = [(s, any(attendu in x for x in casser(n, g))) for s, n, g, attendu in SABOTAGES]
    for s, v in vus: print('✓ détecté' if v else '✗ SURVIT', s)
    print(sum(v for _, v in vus), 'défauts détectés sur', len(vus)); echecs += [s for s, v in vus if not v]
print('\n'.join('✗ ' + e for e in echecs) if echecs else '3 documents Word : aucun écart'); sys.exit(1 if echecs else 0)
