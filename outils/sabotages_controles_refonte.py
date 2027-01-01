"""Sabotages des contrôles ajoutés par la refonte du 10/12/2026 : chaque copie cassée doit faire échouer controles_site.py ; les témoins doivent passer.
    python3 outils/sabotages_controles_refonte.py      (une copie du dépôt par cas, dans le dossier temporaire)"""
import os, re, shutil, subprocess, sys, tempfile
DEPOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
LOG = 'site/logiciels/index.html'
CAS = [
  ('compte redevenu « sur invitation » (étape 1)', LOG, lambda t: t.replace('La création du compte est gratuite et sans engagement.', 'Pendant la phase pilote, la création du compte se fait sur invitation.', 1)),
  ('FAQ : inscription au compte sur invitation', LOG, lambda t: t.replace('Oui pour le compte Legantis&nbsp;: il est gratuit,', "Pendant la phase pilote, l'inscription au compte se fait sur invitation. Le compte est", 1)),
  ('lien d\'inscription au compte retiré', LOG, lambda t: t.replace('https://compte.legantis.net/inscription', 'https://compte.legantis.net/')),
  ('Comptabilité sans accès pilote', LOG, lambda t: t.replace('accès pilote', 'accès libre').replace('sur invitation', 'librement')),
  ('avertissement Stock/Comptabilité du portail retiré', LOG, lambda t: t.replace('ne font pas partie des abonnements Legantis Pro', 'font partie des abonnements Legantis Pro')),
  ('SoftwareApplication sans offre remis', LOG, lambda t: t.replace('"@type": "Brand",\n      "@id": "https://legantis.net/logiciels/#comptabilite"', '"@type": "SoftwareApplication",\n      "@id": "https://legantis.net/logiciels/#comptabilite"', 1)),
  ('Joutia redevenue « en développement »', 'site/e-commerce-marketplace-maroc/index.html', lambda t: t.replace("Nous en éditons une&nbsp;: Joutia, notre marketplace de seconde main, ouverte au public sur le web, l'App Store et Google Play.", "Nous n'en avons pas encore ouvert une au public&nbsp;: notre marketplace de seconde main est en développement.", 1)),
]
TEMOINS = [
  ('Comptabilité « sur invitation » reste admise', LOG, lambda t: t.replace('Legantis Comptabilité reste en accès pilote, sur invitation', 'Legantis Comptabilité reste sur invitation', 1)),
]
def copie():
    d = tempfile.mkdtemp(prefix='sab-refonte-')
    for x in ('site', 'worker', 'outils', 'config'):
        shutil.copytree(os.path.join(DEPOT, x), os.path.join(d, x), ignore=shutil.ignore_patterns('node_modules'))
    return d
def lancer(d):
    r = subprocess.run([sys.executable, os.path.join(d, 'outils', 'controles_site.py'), os.path.join(d, 'site')], capture_output=True, text=True)
    return r.returncode, r.stdout
ok = ko = 0
for nom, f, casse in CAS + TEMOINS:
    d = copie(); chemin = os.path.join(d, f); t = open(chemin, encoding='utf-8').read(); t2 = casse(t)
    if t2 == t: print('✗ MAL FORMÉ :', nom); ko += 1; shutil.rmtree(d); continue
    open(chemin, 'w', encoding='utf-8').write(t2)
    code, sortie = lancer(d); shutil.rmtree(d)
    attendu_echec = (nom, f, casse) in CAS
    bon = (code == 1) if attendu_echec else (code == 0)
    ok += bon; ko += not bon
    print(('✓ ' if bon else '✗ ') + ('détecté : ' if attendu_echec else 'témoin vert : ') + nom + ' → ' + ' | '.join(l.strip()[:150] for l in sortie.split('\n')[2:4]))
print(f'{ok} sur {ok + ko}')
sys.exit(1 if ko else 0)
