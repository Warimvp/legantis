"""Éprouve registre_seo.py et la liste fermée d'hôtes d'audit_en_ligne.py : chaque copie volontairement cassée doit être refusée avec le message attendu.
    python3 outils/sabotages_registre_seo.py      → « n sabotages détectés sur n » ; code 1 si l'un survit."""
import json, os, re, shutil, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audit_en_ligne, registre_seo as R
RAC = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
REG, RED, AUTO, SM = 'config/registre-seo.json', 'config/redirections.json', 'site/logiciels/auto/index.html', 'site/sitemap.xml'
def rempl(f, a, b, n=1):
    def g(t):
        p = os.path.join(t, f); s = open(p, encoding='utf-8').read(); assert a in s, (f, a); open(p, 'w', encoding='utf-8').write(s.replace(a, b, n) if n else s.replace(a, b))
    return g
def page(vise, /, **k):
    def g(t):
        p = os.path.join(t, REG); o = json.load(open(p, encoding='utf-8')); next(x for x in o['pages'] if x["chemin"] == vise).update(k); json.dump(o, open(p, 'w', encoding='utf-8'))
    return g
def sans_liens(chemin):
    def g(t):
        for d, _, fs in os.walk(os.path.join(t, 'site')):
            for f in fs:
                if f == 'index.html':
                    p = os.path.join(d, f); s = open(p, encoding='utf-8').read(); base = R.BASE + os.path.relpath(d, os.path.join(t, 'site')).replace('.', '', 1).lstrip('/') + '/'
                    s2 = re.sub(r'href="([^"]*)"', lambda m: 'href="#"' if R.urlparse(R.urljoin(base.replace('net//', 'net/'), m[1])).path == chemin and 'canonical' not in s[max(0, m.start() - 20):m.start()] else m[0], s)
                    if s2 != s: open(p, 'w', encoding='utf-8').write(s2)
    return g
def titre(fiche): return re.search(r'<title>.*?</title>', open(os.path.join(RAC, 'site', 'logiciels', fiche, 'index.html'), encoding='utf-8').read())[0]
def renvoi(*rs, ecrire=True):
    def g(t):
        json.dump({'redirections': list(rs)}, open(os.path.join(t, RED), 'w', encoding='utf-8'))
        for r in rs if ecrire else ():
            f = R.fichier(os.path.join(t, 'site'), r['source']); os.makedirs(os.path.dirname(f), exist_ok=True)
            if not os.path.exists(f): open(f, 'w', encoding='utf-8').write(R.rendre_renvoi(r['cible']))
    return g
r = lambda s, c, **k: dict(source=s, cible=c, raison='essai', **k)
def fichier_en_plus(t): os.makedirs(t + '/site/nouvelle-page'); shutil.copy(t + '/' + AUTO, t + '/site/nouvelle-page/index.html')
CAS = [
 ('page oubliée du registre', fichier_en_plus, 'absente du registre'),
 ('page publique passée en noindex', rempl(AUTO, 'content="max-image-preview:large"', 'content="noindex"'), 'indexation : registre « index »'),
 ('démonstration rendue indexable dans le registre', page('/realisations/demos/restaurant/', indexation='index'), 'indexation : registre « index »'),
 ('brouillon resté dans site/', page('/logiciels/auto/', statut='brouillon'), 'brouillon présent'),
 ('sitemap retouché à la main', rempl(SM, '<loc>https://legantis.net/logiciels/auto/</loc>', '<loc>https://legantis.net/logiciels/autre/</loc>'), 'différent du registre'),
 ('page privée ajoutée au sitemap', rempl(SM, '</urlset>', '  <url>\n    <loc>https://legantis.net/offre-lancement/</loc>\n  </url>\n</urlset>'), 'différent du registre'),
 ('traduction détachée de son groupe', page('/en/business-software-morocco/', groupe=None), 'différent du registre'),
 ('deux pages françaises dans un groupe', page('/logiciels/auto/', groupe='logiciels'), 'deux pages « fr »'),
 ('adresse externe dans le registre', page('/logiciels/auto/', chemin='https://ailleurs.example/'), 'chemin invalide'),
 ('majuscules dans une adresse', page('/logiciels/auto/', chemin='/logiciels/Auto/'), 'chemin invalide'),
 ('clé en double', page('/logiciels/auto/', cle='logiciels.btp'), 'en double'),
 ('page orpheline', sans_liens('/logiciels/syndic/repartition-charges-copropriete/'), 'orpheline'),
 ('titre dupliqué', rempl(AUTO, titre('auto'), titre('btp')), 'titre identique'),
 ('titre trop long', rempl(AUTO, '<title>', '<title>Un titre beaucoup trop long pour une page de résultats '), 'caractères (maximum 70)'),
 ('og:url d\'une autre page', rempl(AUTO, 'og:url" content="https://legantis.net/logiciels/auto/', 'og:url" content="https://legantis.net/logiciels/btp/'), 'og:url'),
 ('fil d\'Ariane vers une page inconnue', rempl(AUTO, '"item": "https://legantis.net/logiciels/"', '"item": "https://legantis.net/nos-logiciels/"'), 'étape inconnue'),
 ('lien « Learn more »', rempl('site/en/index.html', '>How your data is used</a>', '>Learn more</a>'), 'texte vague'),
 ('redirection en boucle', renvoi(r('/a/', '/b/'), r('/b/', '/a/')), 'chaîne ou en boucle'),
 ('redirection en chaîne', renvoi(r('/a/', '/b/'), r('/b/', '/logiciels/auto/')), 'chaîne ou en boucle'),
 ('redirection vers un autre site', renvoi(r('/a/', '//ailleurs.example/')), 'cible externe'),
 ('redirection vers l\'accueil', renvoi(r('/a/', '/')), 'vers l\'accueil'),
 ('redirection vers une page absente', renvoi(r('/a/', '/nulle-part/')), 'non publiée'),
 ('redirection d\'une page encore publiée', renvoi(r('/logiciels/auto/', '/logiciels/btp/')), 'encore une page du registre'),
 ('redirection sans page de renvoi', renvoi(r('/a/', '/logiciels/auto/'), ecrire=False), 'page de renvoi absente'),
]
ok = 0
def copie(modif):
    t = tempfile.mkdtemp()
    for d in ('site', 'config'): shutil.copytree(os.path.join(RAC, d), os.path.join(t, d), ignore=shutil.ignore_patterns('*.png', '*.webp', '*.jpg', '*.mp4', '*.woff2', '*.xlsx'))
    try: modif(t); return R.analyser(t)[3]
    finally: shutil.rmtree(t)
temoins = [('copie intacte', lambda t: None), ('redirection correcte', renvoi(r('/ancien-garage/', '/logiciels/auto/')))]
with ThreadPoolExecutor(4) as ex: resultats = list(ex.map(lambda c: copie(c[1]), CAS + temoins))
for (nom, modif, attendu), ecarts in zip(CAS, resultats):
    vu = any(attendu in m for _, m in ecarts); ok += vu; print('✓ détecté' if vu else '✗ SURVIT', nom, '' if vu else ecarts[:3])
for (nom, modif), ecarts in zip(temoins, resultats[len(CAS):]):
    ok += not ecarts; print('✓ témoin vert' if not ecarts else '✗ TÉMOIN ROUGE', nom, ecarts[:3] or '')
HOTES = ['http://127.0.0.1/', 'http://localhost/', 'http://169.254.169.254/latest/meta-data/', 'https://legantis.net.ailleurs.example/', 'https://legantis.net@ailleurs.example/', 'file:///etc/passwd', 'https://legantis.net:8443/', 'https://legantis.com/']
for h in HOTES:
    try: audit_en_ligne.lire(h); print('✗ SURVIT hôte admis', h)
    except ValueError: ok += 1; print('✓ hôte refusé', h)
total = len(CAS) + len(temoins) + len(HOTES)
print(f'\n{ok} sabotages détectés sur {total}'); sys.exit(0 if ok == total else 1)
