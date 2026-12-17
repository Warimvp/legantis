"""Éprouve outils/grille_pro.py : la grille réelle passe, chaque grille volontairement fausse échoue (lit la page et l'API en ligne)."""
import copy, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from grille_pro import ecarts, lire, RACINE
conf = json.load(open(os.path.join(RACINE, 'config', 'commercial.json'), encoding='utf-8'))
page = lire(conf['pro']['source'])
api = json.loads(lire(conf['pro']['source_api']))
ok = not ecarts(conf, page, api); print(('✓' if ok else '✗'), 'grille réelle identique à /tarifs et à l\'API', '' if ok else ecarts(conf, page, api))
def casse(nom, f):
    global ok
    c = copy.deepcopy(conf); f(c['pro']); d = bool(ecarts(c, page, api)); ok &= d
    print(('✓ détecté' if d else '✗ SURVIT'), nom)
casse('Essentiel mensuel 89', lambda p: p['abonnements'][0].update(mensuel=89))
casse('Business annuel 2 590', lambda p: p['abonnements'][1].update(annuel=2590))
casse('Intégral mensuel 449', lambda p: p['abonnements'][2].update(mensuel=449))
casse('Business 12 utilisateurs', lambda p: p['abonnements'][1].update(utilisateurs=12))
casse('Intégral 6 logiciels', lambda p: p['abonnements'][2].update(logiciels=6))
casse('Essentiel 20 Go', lambda p: p['abonnements'][0].update(stockage_go=20))
casse('logiciel supplémentaire 129', lambda p: p.update(logiciel_supplementaire=129))
casse('Business et Intégral inversés', lambda p: p.update(abonnements=[p['abonnements'][0], p['abonnements'][2], p['abonnements'][1]]))
casse('Essentiel TTC mensuel 118.00', lambda p: p['abonnements'][0].update(ttc_mensuel='118.00'))
casse('Business TTC annuel 2988.01', lambda p: p['abonnements'][1].update(ttc_annuel='2988.01'))
casse('Intégral sans TTC annuel', lambda p: p['abonnements'][2].pop('ttc_annuel'))
casse('TTC en flottant (118.8)', lambda p: p['abonnements'][0].update(ttc_mensuel=118.8))
casse('TTC des cartes échangés (Essentiel ↔ Business)', lambda p: (p['abonnements'][0].update(ttc_mensuel='298.80'), p['abonnements'][1].update(ttc_mensuel='118.80')))
casse('TVA 10 %', lambda p: p.update(tva=10))
# la page seule (sans l'API) doit aussi refuser un TTC mensuel faux : c'est la ligne « soit … MAD TTC / mois » de la carte
c = copy.deepcopy(conf); c['pro']['abonnements'][1]['ttc_mensuel'] = '298.00'; d = bool(ecarts(c, page)); ok &= d
print(('✓ détecté' if d else '✗ SURVIT'), 'Business TTC mensuel 298.00, page seule')
# et l'API seule (page conforme) doit refuser une carte d'API altérée
a2 = copy.deepcopy(api); a2['cards'][2]['annual']['total_ttc'] = '5988.10'; d = bool(ecarts(conf, page, a2)); ok &= d
print(('✓ détecté' if d else '✗ SURVIT'), 'API : TTC annuel d\'Intégral changé côté Pro')
print('tout passe' if ok else 'ÉCHECS'); sys.exit(0 if ok else 1)
