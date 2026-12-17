"""Compare la grille Legantis Pro de config/commercial.json (bloc « pro ») à la page publique https://pro.legantis.net/tarifs.
Le serveur de Pro calcule les prix : le site ne doit afficher que ce que cette page affiche.
Les TTC (ttc_mensuel, ttc_annuel) sont des chaînes décimales recopiées du champ « cards » de l'API publique /api/v1/tarifs :
le site ne les recalcule jamais, ce contrôle les compare à l'API (mensuel et annuel) et à la page (« soit … MAD TTC / mois »).
    python3 outils/grille_pro.py [FICHIER_HTML [FICHIER_JSON]]   sans fichier : lit la page et l'API en ligne ; code 1 au moindre écart."""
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
DECIMAL = re.compile(r'\d+\.\d{2}')
def ttc_fr(v):   # « 1188.00 » → « 1 188,00 » : mise en forme seulement, aucun calcul
    e, c = v.split('.'); return f'{int(e):,}'.replace(',', ' ') + ',' + c
def ecarts(conf, page, api=None):   # api : réponse de /api/v1/tarifs (None : TTC contrôlés sur la page seulement)
    pro, t, e = conf.get('pro') or {}, texte(page), []
    if not pro.get('valide'): return e
    a = pro['abonnements']
    ligne = lambda cle, unite: ' '.join(f'{mad(x[cle])} MAD HT / {unite}' for x in a)
    if 'Prix mensuel ' + ligne('mensuel', 'mois') not in t: e.append('prix mensuels du comparatif')
    if 'Prix annuel ' + ligne('annuel', 'an') not in t: e.append('prix annuels du comparatif')
    for x in a:
        ttc = f'(?:soit {re.escape(ttc_fr(x["ttc_mensuel"]))} MAD TTC / mois )?' if isinstance(x.get('ttc_mensuel'), str) and DECIMAL.fullmatch(x['ttc_mensuel']) else ''   # ligne TTC de la carte (pro 5aff4ff)
        if not re.search(rf'{re.escape(x["nom"])} .{{0,160}}?{mad(x["mensuel"])} MAD HT / mois {ttc}{x["logiciels"]} logiciels?\b', t) and not re.search(rf'{re.escape(x["nom"])} .{{0,160}}?{mad(x["mensuel"])} MAD HT / mois {ttc}Les {x["logiciels"]} logiciels', t):
            e.append(f'carte {x["nom"]} (prix, nombre de logiciels)')
        if f'{x["utilisateurs"]} utilisateurs' not in t or f'{x["stockage_go"]} Go' not in t: e.append(f'{x["nom"]} : utilisateurs ou stockage')
    cartes = {c.get('offer'): c for c in ((api or {}).get('cards') or [])} if api is not None else None
    if api is not None and len(cartes) != len(a): e.append('API : nombre de cartes différent')
    for x in a:
        for cle, periode, unite in (('ttc_mensuel', 'monthly', 'mois'), ('ttc_annuel', 'annual', 'an')):
            v = x.get(cle)
            if not isinstance(v, str) or not DECIMAL.fullmatch(v): e.append(f'{x["nom"]} : {cle} absent ou pas une chaîne décimale'); continue
            if cartes is not None and ((cartes.get(x['id']) or {}).get(periode) or {}).get('total_ttc') != v: e.append(f'{x["nom"]} : {cle} différent de l\'API')
            if cartes is not None and ((cartes.get(x['id']) or {}).get(periode) or {}).get('total_ht') != f'{x["mensuel" if periode == "monthly" else "annuel"]}.00': e.append(f'{x["nom"]} : HT {periode} différent de l\'API')
        if isinstance(x.get('ttc_mensuel'), str) and DECIMAL.fullmatch(x['ttc_mensuel']) and not re.search(rf'{re.escape(x["nom"])} .{{0,220}}?soit {re.escape(ttc_fr(x["ttc_mensuel"]))} MAD TTC / mois', t):
            e.append(f'carte {x["nom"]} : TTC mensuel absent de la page')
    if api is not None and str((api.get('grid') or {}).get('tax', {}).get('rate', '')) != f'{pro["tva"]}.00': e.append('API : taux de TVA différent')
    ess = a[0]; sup = pro['logiciel_supplementaire']
    if f'{ess["nom"]} + 1 logiciel supplémentaire {mad(ess["mensuel"] + sup)} MAD HT / mois' not in t: e.append('logiciel supplémentaire')
    return e
if __name__ == '__main__':
    conf = json.load(open(os.path.join(RACINE, 'config', 'commercial.json'), encoding='utf-8'))
    if len(sys.argv) > 1: page = open(sys.argv[1], encoding='utf-8').read()
    else: page = lire((conf.get('pro') or {}).get('source', 'https://pro.legantis.net/tarifs'))
    if len(sys.argv) > 2: api = json.load(open(sys.argv[2], encoding='utf-8'))
    else: api = json.loads(lire((conf.get('pro') or {}).get('source_api', 'https://pro.legantis.net/api/v1/tarifs')))
    e = ecarts(conf, page, api)
    print('grille Pro identique à /tarifs' if not e else 'ÉCARTS : ' + ' ; '.join(e)); sys.exit(1 if e else 0)
