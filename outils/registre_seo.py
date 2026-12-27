"""Registre central des pages (config/registre-seo.json) : chaque page du site y est déclarée une fois, avec sa langue, son type, son indexation et
ses traductions. Le sitemap en est tiré ; les pages, le sitemap et le registre sont comparés.
    python3 outils/registre_seo.py                 contrôle ; sortie 1 au premier écart (ne modifie rien)
    python3 outils/registre_seo.py --sitemap       réécrit site/sitemap.xml depuis le registre, puis lancer outils/lastmod.py pour les dates
    python3 outils/registre_seo.py --export FICHIER.csv|.json    inventaire des pages (URL, type, HTTP attendu, profondeur, liens, défauts)
    --racine DOSSIER : une autre copie du dépôt (sabotages).
Champs d'une page : cle, chemin, langue, type, statut (publiee | brouillon), indexation (index | noindex), groupe (même groupe = traductions), produit, grappe.
Une page « index » et « publiee » est au sitemap ; toute autre n'y est jamais. Un brouillon n'a pas de fichier dans site/ (le site publie tout le dossier).
Les règles déjà tenues par controles_site.py (h1, titre et canonical présents, liens cassés, hreflang du <head> = sitemap) ne sont pas répétées ici."""
import csv, json, os, re, sys
from collections import deque
from html.parser import HTMLParser
from urllib.parse import urljoin, urlparse

BASE = 'https://legantis.net/'
TYPES = {'accueil', 'service', 'logiciel', 'guide', 'preuve', 'conversion', 'marque', 'legal', 'recrutement', 'demonstration', 'technique'}
PROFONDEUR_MAX = 3          # clics depuis l'accueil de la langue
LIENS_VAGUES = {'en savoir plus', 'savoir plus', 'lire la suite', 'cliquez ici', 'ici', 'plus', 'learn more', 'read more', 'click here', 'here', 'more', 'المزيد', 'اقرأ المزيد', 'اعرف المزيد', 'هنا'}   # un lien dit où il mène
TITRE_MAX, DESCRIPTION_MAX = 70, 170   # garde-fou en caractères ; la mesure en pixels reste celle de CLAUDE.md


class Page(HTMLParser):
    def __init__(s, html):
        super().__init__(); s.liens = []; s.meta = {}; s.titre = ''; s.h1 = ''; s.canon = None; s.alt = {}; s.ld = []; s.images = []; s.refresh = None
        s._dans = None; s.texte = []; s.textes_liens = []; s._lien = None; s.feed(html)
    def handle_starttag(s, t, a):
        a = dict(a)
        if t == 'a': s._lien = [a.get('aria-label') or '', '']
        if t == 'a' and a.get('href') and 'nofollow' not in (a.get('rel') or ''): s.liens.append(a['href'])
        elif t == 'meta':
            if (a.get('http-equiv') or '').lower() == 'refresh': s.refresh = a.get('content')
            s.meta[a.get('name') or a.get('property')] = a.get('content') or ''
        elif t == 'link' and a.get('rel') == 'canonical': s.canon = a.get('href')
        elif t == 'link' and a.get('rel') == 'alternate' and a.get('hreflang'): s.alt[a['hreflang']] = a.get('href')
        elif t == 'img': s.images.append(a)
        if t in ('title', 'h1', 'script', 'style'):
            s._dans = 'ld' if t == 'script' and a.get('type') == 'application/ld+json' else t
            if s._dans == 'ld': s.ld.append('')
    def handle_endtag(s, t):
        if t == 'a' and s._lien: s.textes_liens.append(' '.join((s._lien[0] or s._lien[1]).split())); s._lien = None
        if t in ('title', 'h1', 'script', 'style'): s._dans = None
    def handle_data(s, d):
        if s._lien: s._lien[1] += d
        if s._dans == 'title': s.titre += d
        elif s._dans == 'ld': s.ld[-1] += d
        elif s._dans in (None, 'h1'):
            s.texte.append(d)
            if s._dans == 'h1': s.h1 += d
    def objets(s):
        for bloc in s.ld:
            try: o = json.loads(bloc)
            except ValueError: continue
            yield from (o.get('@graph', [o]) if isinstance(o, dict) else o)


def fichier(site, chemin): return os.path.join(site, chemin.lstrip('/'), 'index.html') if chemin.endswith('/') else os.path.join(site, chemin.lstrip('/'))


def alternates(pages):
    """{chemin: [(langue, url), …, ('x-default', url)]} pour les groupes de plusieurs pages publiées ; x-default = la page française du groupe."""
    groupes = {}
    for p in pages:
        if p.get('groupe') and p['statut'] == 'publiee' and p['indexation'] == 'index': groupes.setdefault(p['groupe'], []).append(p)
    sortie = {}
    for membres in groupes.values():
        if len(membres) < 2: continue
        rang = {'fr': 0, 'en': 1, 'ar': 2}
        m = sorted(membres, key=lambda p: rang.get(p['langue'], 9))
        liste = [(p['langue'], BASE + p['chemin'][1:]) for p in m] + [('x-default', BASE + m[0]['chemin'][1:])]
        for p in m: sortie[p['chemin']] = liste
    return sortie


def rendre_sitemap(pages, dates):
    alt = alternates(pages); s = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">']
    ech = lambda u: u.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;').replace('"', '&quot;')
    for p in pages:
        if p['statut'] != 'publiee' or p['indexation'] != 'index': continue
        url = BASE + p['chemin'][1:]
        s += ['  <url>', f'    <loc>{ech(url)}</loc>']
        if dates.get(url): s.append(f'    <lastmod>{dates[url]}</lastmod>')
        s += [f'    <xhtml:link rel="alternate" hreflang="{l}" href="{ech(h)}"/>' for l, h in alt.get(p['chemin'], [])]
        s.append('  </url>')
    return '\n'.join(s + ['</urlset>']) + '\n'


def analyser(racine):
    site = os.path.join(racine, 'site')
    pages = json.load(open(os.path.join(racine, 'config', 'registre-seo.json'), encoding='utf-8'))['pages']
    redirections = json.load(open(os.path.join(racine, 'config', 'redirections.json'), encoding='utf-8'))['redirections']
    ecarts = []; e = lambda chemin, message: ecarts.append((chemin, message))
    # 1. le registre lui-même
    vus = {}
    for p in pages:
        c = p.get('chemin', '?')
        for champ in ('cle', 'chemin', 'langue', 'type', 'statut', 'indexation'):
            if not p.get(champ): e(c, f'registre : champ « {champ} » absent')
        for champ in ('cle', 'chemin'):
            if (champ, p.get(champ)) in vus: e(c, f'registre : {champ} « {p.get(champ)} » en double')
            vus[champ, p.get(champ)] = 1
        if not re.fullmatch(r'/(?:[a-z0-9]+(?:-[a-z0-9]+)*/)*(?:404\.html)?', c): e(c, 'registre : chemin invalide (minuscules, tirets, barre finale, jamais une adresse externe)')
        if p.get('type') not in TYPES: e(c, f'registre : type « {p.get("type")} » inconnu')
        if p.get('statut') not in ('publiee', 'brouillon'): e(c, f'registre : statut « {p.get("statut")} » inconnu')
        if p.get('indexation') not in ('index', 'noindex'): e(c, f'registre : indexation « {p.get("indexation")} » inconnue')
    connus = {p['chemin']: p for p in pages if p.get('chemin')}
    langues = {}
    for p in pages:
        if p.get('groupe'):
            if (p['groupe'], p['langue']) in langues: e(p['chemin'], f'registre : deux pages « {p["langue"]} » dans le groupe {p["groupe"]}')
            langues[p['groupe'], p['langue']] = 1
    # 2. registre et fichiers
    sources = {r['source'] for r in redirections}
    presents = set()
    for d, _, fs in os.walk(site):
        for f in fs:
            if f.endswith('.html'):
                rel = '/' + os.path.relpath(os.path.join(d, f), site).replace(os.sep, '/')
                presents.add(re.sub(r'index\.html$', '', rel))
    for c in sorted(presents - set(connus) - sources): e(c, 'page présente dans site/ mais absente du registre')
    lues = {}
    for c, p in connus.items():
        if p['statut'] == 'brouillon':
            if c in presents: e(c, 'brouillon présent dans site/ : il serait publié')
            continue
        if c not in presents: e(c, 'page du registre sans fichier'); continue
        q = lues[c] = Page(open(fichier(site, c), encoding='utf-8').read())
        noindex = 'noindex' in q.meta.get('robots', '')
        if noindex != (p['indexation'] == 'noindex'): e(c, f'indexation : registre « {p["indexation"]} », page « {q.meta.get("robots") or "sans balise robots"} »')
    # 3. sitemap = registre (dates mises à part, tenues par lastmod.py)
    sm = open(os.path.join(site, 'sitemap.xml'), encoding='utf-8').read()
    dates = dict(re.findall(r'<loc>([^<]+)</loc>\s*<lastmod>([^<]+)</lastmod>', sm))
    if sm != rendre_sitemap(pages, dates): e('/sitemap.xml', 'différent du registre : lancer registre_seo.py --sitemap')
    # 4. profondeur et pages orphelines, par de vrais liens <a href>
    def cibles(c):
        for h in lues[c].liens:
            u = urlparse(urljoin(BASE + c[1:], h))
            if u.scheme in ('http', 'https') and u.netloc == 'legantis.net' and u.path in lues and u.path != c: yield u.path
    entrants = {c: set() for c in lues}
    for c in lues:
        for x in cibles(c): entrants[x].add(c)
    profondeur = {}
    for depart in [c for c in ('/', '/en/') if c in lues]:
        file = deque([(depart, 0)])
        while file:
            c, n = file.popleft()
            if c in profondeur and profondeur[c] <= n: continue
            profondeur[c] = n; file.extend((x, n + 1) for x in cibles(c))
    titres, descriptions = {}, {}
    for c, q in lues.items():
        p = connus[c]
        if p['indexation'] != 'index': continue
        if c not in ('/', '/en/') and not {x for x in entrants[c] if connus[x]['indexation'] == 'index'}: e(c, 'page orpheline : aucun lien <a href> depuis une page indexable')
        elif profondeur.get(c, 99) > PROFONDEUR_MAX: e(c, f'profondeur {profondeur.get(c, "infinie")} clics (maximum {PROFONDEUR_MAX})')
        if len(q.titre) > TITRE_MAX: e(c, f'titre de {len(q.titre)} caractères (maximum {TITRE_MAX})')
        if len(q.meta.get('description', '')) > DESCRIPTION_MAX: e(c, f'description de {len(q.meta["description"])} caractères (maximum {DESCRIPTION_MAX})')
        for quoi, table, valeur in (('titre', titres, q.titre), ('description', descriptions, q.meta.get('description'))):
            if valeur in table: e(c, f'{quoi} identique à {table[valeur]}')
            table[valeur] = c
        if q.meta.get('og:url') != BASE + c[1:]: e(c, f'og:url « {q.meta.get("og:url")} » différent de l\'adresse')
        for x in q.textes_liens:
            if x.lower().strip(' .…→') in LIENS_VAGUES: e(c, f'lien au texte vague « {x} » : dire où il mène')
        # fil d'Ariane : positions 1..n, dernière étape = la page, étapes intermédiaires connues du registre
        for o in q.objets():
            if o.get('@type') != 'BreadcrumbList': continue
            el = o.get('itemListElement', [])
            if [x.get('position') for x in el] != list(range(1, len(el) + 1)): e(c, 'fil d\'Ariane : positions non continues')
            for x in el:
                it = x.get('item'); it = it.get('@id') if isinstance(it, dict) else it
                if it and (not it.startswith(BASE) or urlparse(it).path not in connus): e(c, f'fil d\'Ariane : étape inconnue {it}')
    # 5. redirections (GitHub Pages n'envoie pas de 301 : une page de renvoi, voir ecrire_renvoi)
    table = {}
    for r in redirections:
        s, t = r.get('source', '?'), r.get('cible', '')
        if s in table: e(s, 'redirection : source en double')
        table[s] = t
        if not r.get('raison'): e(s, 'redirection : raison absente')
        if s in connus: e(s, 'redirection : la source est encore une page du registre')
        if not t.startswith('/') or t.startswith('//'): e(s, f'redirection : cible externe ou invalide « {t} »')
        elif t == '/': e(s, 'redirection vers l\'accueil : viser une page équivalente, sinon laisser le 404')
        elif t in {x.get('source') for x in redirections}: e(s, f'redirection en chaîne ou en boucle par {t}')
        elif connus.get(t, {}).get('statut') != 'publiee': e(s, f'redirection : cible {t} non publiée')
        if s not in presents: e(s, 'redirection : page de renvoi absente (registre_seo.py --renvois)')
        elif open(fichier(site, s), encoding='utf-8').read() != rendre_renvoi(t): e(s, 'redirection : page de renvoi différente de la règle')
    infos = {c: dict(profondeur=profondeur.get(c), liens_entrants=len(entrants.get(c, ())), mots=len(' '.join(q.texte).split()), titre=q.titre.strip(), description=q.meta.get('description', ''),
                     h1=' '.join(q.h1.split()), canonique=q.canon, types_jsonld=sorted({t for o in q.objets() for t in ([o['@type']] if isinstance(o.get('@type'), str) else o.get('@type') or [])}),
                     images_sans_dimensions=sum(1 for i in q.images if not (i.get('width') and i.get('height')))) for c, q in lues.items()}
    return pages, redirections, infos, ecarts, dates


def rendre_renvoi(cible):
    u = BASE + cible[1:]
    return (f'<!doctype html>\n<html lang="fr">\n<head>\n<meta charset="utf-8">\n<title>Page déplacée — Legantis</title>\n<meta http-equiv="refresh" content="0; url={u}">\n'
            f'<link rel="canonical" href="{u}">\n</head>\n<body>\n<h1>Page déplacée</h1>\n<p><a href="{u}">Ouvrir la nouvelle page</a></p>\n</body>\n</html>\n')


def main():
    a = sys.argv[1:]
    racine = a[a.index('--racine') + 1] if '--racine' in a else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
    if '--renvois' in a:
        for r in json.load(open(os.path.join(racine, 'config', 'redirections.json'), encoding='utf-8'))['redirections']:
            f = fichier(os.path.join(racine, 'site'), r['source']); os.makedirs(os.path.dirname(f), exist_ok=True)
            if os.path.exists(f) and 'http-equiv="refresh"' not in open(f, encoding='utf-8').read(): sys.exit(f'{r["source"]} : une vraie page existe encore, rien n\'est écrasé')
            open(f, 'w', encoding='utf-8').write(rendre_renvoi(r['cible']))
    pages, redirections, infos, ecarts, dates = analyser(racine)
    if '--sitemap' in a:
        open(os.path.join(racine, 'site', 'sitemap.xml'), 'w', encoding='utf-8').write(rendre_sitemap(pages, dates))
        print('sitemap écrit depuis le registre ; lancer maintenant outils/lastmod.py'); return
    if '--export' in a:
        f = a[a.index('--export') + 1]; defauts = {}
        for c, m in ecarts: defauts.setdefault(c, []).append(m)
        lignes = [dict(url=BASE + p['chemin'][1:], **{k: p.get(k) for k in ('cle', 'langue', 'type', 'statut', 'indexation', 'groupe', 'produit', 'grappe')}, lastmod=dates.get(BASE + p['chemin'][1:]),
                       **infos.get(p['chemin'], {}), defauts=defauts.get(p['chemin'], [])) for p in pages]
        with open(f, 'w', encoding='utf-8', newline='') as s:
            if f.endswith('.json'): json.dump({'site': BASE, 'pages': lignes, 'redirections': redirections}, s, ensure_ascii=False, indent=1)
            else:
                w = csv.DictWriter(s, list(lignes[0]) + [k for k in lignes[-1] if k not in lignes[0]], restval=''); w.writeheader()
                w.writerows({k: ' | '.join(v) if isinstance(v, list) else '' if v is None else v for k, v in l.items()} for l in lignes)
        print(f'{len(lignes)} pages exportées vers {f}'); return
    index = sum(p['indexation'] == 'index' and p['statut'] == 'publiee' for p in pages)
    print(f'{len(pages)} pages au registre, dont {index} indexables ; {len(redirections)} redirection(s) ; profondeur maximale {max((i["profondeur"] or 0) for c, i in infos.items())}')
    print('\n'.join(f'✗ {c} : {m}' for c, m in ecarts) or 'registre conforme')
    sys.exit(1 if ecarts else 0)


if __name__ == '__main__': main()
