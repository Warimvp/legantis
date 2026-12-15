"""Compare la grille Legantis Pro de config/commercial.json (bloc « pro ») à la page publique https://pro.legantis.net/tarifs.
Le serveur de Pro calcule les prix : le site ne doit afficher que ce que cette page affiche.
    python3 outils/grille_pro.py [FICHIER_HTML]   sans fichier : lit la page en ligne ; code 1 au moindre écart."""
import html, json, os, re, subprocess, sys
RACINE = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
def texte(page):
    v = html.unescape(re.sub(r'<script.*?</script>|<style.*?</style>', '', page, flags=re.S))
    return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', v).replace(' ', ' ').replace('\xa0', ' '))
def lire(url):   # curl : le Python de la machine n'a pas les certificats racine
    r = subprocess.run(['curl', '-sSf', '--max-time', '30', url], capture_output=True)
    if r.returncode: raise SystemExit(f'page illisible : {url}')
    return r.stdout.decode('utf-8')
def mad(n): return f'{n:,}'.replace(',', ' ')
def ecarts(conf, page):
    pro, t, e = conf.get('pro') or {}, texte(page), []
    if not pro.get('valide'): return e
    a = pro['abonnements']
    ligne = lambda cle, unite: ' '.join(f'{mad(x[cle])} MAD HT / {unite}' for x in a)
    if 'Prix mensuel ' + ligne('mensuel', 'mois') not in t: e.append('prix mensuels du comparatif')
    if 'Prix annuel ' + ligne('annuel', 'an') not in t: e.append('prix annuels du comparatif')
    for x in a:
        if not re.search(rf'{re.escape(x["nom"])} .{{0,160}}?{mad(x["mensuel"])} MAD HT / mois {x["logiciels"]} logiciels?\b', t) and not re.search(rf'{re.escape(x["nom"])} .{{0,160}}?{mad(x["mensuel"])} MAD HT / mois Les {x["logiciels"]} logiciels', t):
            e.append(f'carte {x["nom"]} (prix, nombre de logiciels)')
        if f'{x["utilisateurs"]} utilisateurs' not in t or f'{x["stockage_go"]} Go' not in t: e.append(f'{x["nom"]} : utilisateurs ou stockage')
    ess = a[0]; sup = pro['logiciel_supplementaire']
    if f'{ess["nom"]} + 1 logiciel supplémentaire {mad(ess["mensuel"] + sup)} MAD HT / mois' not in t: e.append('logiciel supplémentaire')
    return e
if __name__ == '__main__':
    conf = json.load(open(os.path.join(RACINE, 'config', 'commercial.json'), encoding='utf-8'))
    if len(sys.argv) > 1: page = open(sys.argv[1], encoding='utf-8').read()
    else: page = lire((conf.get('pro') or {}).get('source', 'https://pro.legantis.net/tarifs'))
    e = ecarts(conf, page)
    print('grille Pro identique à /tarifs' if not e else 'ÉCARTS : ' + ' ; '.join(e)); sys.exit(1 if e else 0)
