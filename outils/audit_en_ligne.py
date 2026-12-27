"""Audit du site EN LIGNE, piloté par config/registre-seo.json. Lecture seule : des GET, quatre à la fois, sur une liste fermée d'hôtes Legantis.
    python3 outils/audit_en_ligne.py [--json FICHIER]      sortie 1 s'il y a un défaut
Contrôle : code HTTP, redirection inattendue, titre / canonical / robots identiques au fichier local, vrai 404, variantes http et www, robots.txt en texte,
sitemap lisible et égal au registre, espaces privés jamais indexables. À lancer après une mise en ligne, ou chaque semaine."""
import gzip, json, os, re, ssl, sys, time, urllib.error, urllib.request
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urlparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from registre_seo import BASE, Page, fichier
RACINE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
PRIVES = ['pro', 'demo-pro', 'compte', 'stock', 'compta', 'demo-compta', 'crm']      # noindex attendu (balise ou en-tête)
HOTES = {'legantis.net', 'www.legantis.net'} | {f'{h}.legantis.net' for h in PRIVES}
TAILLE_MAX, DELAI = 3_000_000, 20
TLS = ssl.create_default_context(cafile='/etc/ssl/cert.pem' if os.path.exists('/etc/ssl/cert.pem') else None)   # le Python de python.org n'a pas de certificats


class SansSuivre(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a): return None


OUVREUR = urllib.request.build_opener(SansSuivre, urllib.request.HTTPSHandler(context=TLS), urllib.request.ProxyHandler({}))


def lire(url):
    u = urlparse(url)
    if u.scheme not in ('http', 'https') or u.hostname not in HOTES or u.port or u.username: raise ValueError(f'hôte non autorisé : {url}')
    t = time.time(); req = urllib.request.Request(url, headers={'User-Agent': 'LegantisAudit/1.0', 'Accept-Encoding': 'gzip', 'Cache-Control': 'no-cache'})
    try: r = OUVREUR.open(req, timeout=DELAI)
    except urllib.error.HTTPError as x: r = x
    except Exception as x: return dict(url=url, code=0, erreur=type(x).__name__, corps='', vers=None, entetes={}, ms=int((time.time() - t) * 1000), octets=0)
    brut = r.read(TAILLE_MAX); ms = int((time.time() - t) * 1000)
    corps = gzip.decompress(brut) if r.headers.get('Content-Encoding') == 'gzip' else brut
    return dict(url=url, code=r.status if hasattr(r, 'status') else r.code, corps=corps.decode('utf-8', 'replace'), vers=r.headers.get('Location'), entetes={k.lower(): v for k, v in r.headers.items()}, ms=ms, octets=len(brut))


def main():
    pages = [p for p in json.load(open(os.path.join(RACINE, 'config', 'registre-seo.json'), encoding='utf-8'))['pages'] if p['statut'] == 'publiee']
    defauts = []; d = lambda u, gravite, m: defauts.append(dict(url=u, gravite=gravite, constat=m))
    speciales = [('http://legantis.net/', BASE), ('http://www.legantis.net/', BASE), ('https://www.legantis.net/', BASE), (BASE + 'logiciels', BASE + 'logiciels/')]
    inconnue = BASE + 'page-qui-n-existe-pas-controle/'
    urls = [BASE + p['chemin'][1:] for p in pages] + [u for u, _ in speciales] + [inconnue, BASE + 'robots.txt', BASE + 'sitemap.xml'] + [f'https://{h}.legantis.net/' for h in PRIVES]
    with ThreadPoolExecutor(4) as ex: rep = {r['url']: r for r in ex.map(lire, urls)}
    lignes = []
    for p in pages:
        u = BASE + p['chemin'][1:]; r = rep[u]; lignes.append(dict(url=u, code=r['code'], ms=r['ms'], octets_transferes=r['octets']))
        if r['code'] != 200: d(u, 'P0', f'code {r["code"]} {r.get("erreur", "")} {r["vers"] or ""}'.strip()); continue
        en, local = Page(r['corps']), Page(open(fichier(os.path.join(RACINE, 'site'), p['chemin']), encoding='utf-8').read())
        for quoi, a, b in (('titre', en.titre, local.titre), ('canonical', en.canon, local.canon), ('robots', en.meta.get('robots'), local.meta.get('robots')), ('h1', en.h1, local.h1)):
            if a != b: d(u, 'P1', f'{quoi} en ligne « {a} », local « {b} »')
        if p['indexation'] == 'index' and ('noindex' in (en.meta.get('robots') or '') or 'noindex' in r['entetes'].get('x-robots-tag', '')): d(u, 'P0', 'page publique en noindex')
        if p['indexation'] == 'index' and len(' '.join(en.texte).split()) < 150: d(u, 'P1', 'moins de 150 mots dans le HTML initial')
    for u, cible in speciales:
        r = rep[u]
        if r['code'] not in (301, 308) or r['vers'] != cible: d(u, 'P1', f'redirection attendue vers {cible}, reçu {r["code"]} {r["vers"]}')
    if rep[inconnue]['code'] != 404: d(inconnue, 'P0', f'adresse inconnue : code {rep[inconnue]["code"]} au lieu de 404')
    r = rep[BASE + 'robots.txt']
    if r['code'] != 200 or not r['entetes'].get('content-type', '').startswith('text/plain') or f'Sitemap: {BASE}sitemap.xml' not in r['corps'] or re.search(r'^Disallow: /\s*$', r['corps'], re.M): d(r['url'], 'P0', 'robots.txt absent, bloquant ou sans sitemap')
    r = rep[BASE + 'sitemap.xml']; attendu = {BASE + p['chemin'][1:] for p in pages if p['indexation'] == 'index'}; lu = set(re.findall(r'<loc>([^<]+)</loc>', r['corps']))
    if r['code'] != 200 or lu != attendu: d(r['url'], 'P0', f'sitemap en ligne : {len(lu)} adresses, registre {len(attendu)} ; écart {sorted(lu ^ attendu)[:5]}')
    for h in PRIVES:
        u = f'https://{h}.legantis.net/'; r = rep[u]; vu = r
        if r['code'] in (301, 302, 303, 307, 308) and r['vers']:
            suite = urllib.parse.urljoin(u, r['vers'])
            if urlparse(suite).hostname in HOTES: vu = lire(suite)
        ok = any('noindex' in x['entetes'].get('x-robots-tag', '') or 'noindex' in (Page(x['corps']).meta.get('robots') or '') for x in (r, vu))
        lignes.append(dict(url=u, code=r['code'], ms=r['ms'], octets_transferes=r['octets']))
        if r['code'] == 0 or r['code'] >= 500: d(u, 'P1', f'code {r["code"]}')
        elif not ok: d(u, 'P0', 'espace privé sans noindex')
    if '--json' in sys.argv: json.dump(dict(date=time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()), requetes=len(urls), pages=lignes, defauts=defauts), open(sys.argv[sys.argv.index('--json') + 1], 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    t = sorted(x['ms'] for x in lignes)
    print(f'{len(urls)} adresses lues ; réponse médiane {t[len(t) // 2]} ms, la plus lente {t[-1]} ms')
    print('\n'.join(f'✗ {x["gravite"]} {x["url"]} : {x["constat"]}' for x in defauts) or 'aucun défaut en ligne')
    sys.exit(1 if defauts else 0)


if __name__ == '__main__': main()
