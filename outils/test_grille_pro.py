"""Éprouve outils/grille_pro.py : la grille réelle passe, chaque grille volontairement fausse échoue (lit la page en ligne)."""
import copy, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from grille_pro import ecarts, lire, RACINE
conf = json.load(open(os.path.join(RACINE, 'config', 'commercial.json'), encoding='utf-8'))
page = lire(conf['pro']['source'])
ok = not ecarts(conf, page); print(('✓' if ok else '✗'), 'grille réelle identique à /tarifs', '' if ok else ecarts(conf, page))
def casse(nom, f):
    global ok
    c = copy.deepcopy(conf); f(c['pro']); d = bool(ecarts(c, page)); ok &= d
    print(('✓ détecté' if d else '✗ SURVIT'), nom)
casse('Essentiel mensuel 89', lambda p: p['abonnements'][0].update(mensuel=89))
casse('Business annuel 2 590', lambda p: p['abonnements'][1].update(annuel=2590))
casse('Intégral mensuel 449', lambda p: p['abonnements'][2].update(mensuel=449))
casse('Business 12 utilisateurs', lambda p: p['abonnements'][1].update(utilisateurs=12))
casse('Intégral 6 logiciels', lambda p: p['abonnements'][2].update(logiciels=6))
casse('Essentiel 20 Go', lambda p: p['abonnements'][0].update(stockage_go=20))
casse('logiciel supplémentaire 129', lambda p: p.update(logiciel_supplementaire=129))
casse('Business et Intégral inversés', lambda p: p.update(abonnements=[p['abonnements'][0], p['abonnements'][2], p['abonnements'][1]]))
print('tout passe' if ok else 'ÉCHECS'); sys.exit(0 if ok else 1)
