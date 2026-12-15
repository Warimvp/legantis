"""Navigation orientée client des pages françaises (parcours commercial du 15/12/2026).

Le site reste statique et sans build : ce script réécrit, dans chaque page française qui porte la barre du site, la navigation
du bureau (<nav class="nav-bureau">), le bouton de la barre (barre-cta), le menu plein écran (<nav id="menu">) et la colonne
« Logiciels » du pied. Les liens sont relatifs à la profondeur de la page, comme partout ailleurs sur le site.

Deux parcours, jamais mélangés :
  - pages LOGICIELS (accueil, /logiciels/ et tout ce qui est dessous) : bouton permanent « Essai gratuit 30 jours » vers
    https://pro.legantis.net/essai (avec ?logiciel=<fiche> sous une fiche : le choix survit à l'inscription) ;
  - pages SUR MESURE (prestations, réalisations, études de cas, guides de prix…) : bouton « Demander un devis gratuit »
    vers le simulateur, comme avant.
Le lien « Demander un devis gratuit » du pied (pied-devis) reste partout : il sert le parcours sur mesure.

    python3 outils/navigation.py             réécrit les pages
    python3 outils/navigation.py --verifier  sort 1 si une page n'est pas à jour
"""
import os, re, sys

RACINE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'site')
PRO = 'https://pro.legantis.net'
DEMO_PRO = 'https://demo-pro.legantis.net/demo'
DEMO_COMPTA = 'https://demo-compta.legantis.net/demo'

# (fiche, nom du logiciel, métier tel que le visiteur le dit)
FICHES = (
    ('auto', 'Legantis Auto', 'Garage et atelier'),
    ('rh', 'Legantis RH', 'Ressources humaines'),
    ('btp', 'Legantis BTP', 'Chantiers du bâtiment'),
    ('intervention', 'Legantis Intervention', 'Interventions et maintenance'),
    ('immobilier', 'Legantis Immobilier', 'Gestion locative'),
    ('syndic', 'Legantis Syndic', 'Copropriété'),
    ('e-doc', 'Legantis E-Doc', 'Documents de l\'entreprise'),
)
SERVICES = (
    ('creation-site-web-casablanca/', 'Création de site web'),
    ('offre-lancement/', 'Offre Visibilité'),
    ('application-web-maroc/', 'Application web'),
    ('application-mobile-casablanca/', 'Application mobile'),
    ('logiciel-sur-mesure-maroc/', 'Logiciel sur mesure'),
    ('e-commerce-marketplace-maroc/', 'E-commerce et marketplace'),
    ('automatisation-integrations-maroc/', 'Automatisation et intégrations'),
    ('commandes/', 'Logiciel de commandes'),
    ('conseil-reprise-application-maroc/', 'Conseil et reprise'),
    ('realisations/', 'Réalisations'),
)
RESSOURCES = (
    ('logiciels/rh/gestion-des-conges-maroc/', 'Guide : congés au Maroc'),
    ('logiciels/immobilier/quittance-de-loyer-maroc/', 'Guide : quittance de loyer'),
    ('logiciels/syndic/repartition-charges-copropriete/', 'Guide : charges de copropriété'),
    ('logiciel-sur-mesure-ou-standard/', 'Logiciel standard ou sur mesure ?'),
    ('prix-site-web-maroc/', 'Prix d\'un site web au Maroc'),
    (PRO + '/aide', 'Centre d\'aide Legantis Pro'),
    (PRO + '/aide/academy', 'Legantis Academy'),
)

EXCLUS = ('en/', 'ar/', 'realisations/demos/')


def pages():
    for dossier, _, noms in os.walk(RACINE):
        rel = os.path.relpath(dossier, RACINE).replace(os.sep, '/')
        rel = '' if rel == '.' else rel + '/'
        if 'index.html' in noms and not rel.startswith(EXCLUS):
            yield rel, os.path.join(dossier, 'index.html')


def logiciel_de(rel):
    """Fiche dont dépend la page (fiche elle-même ou guide rangé dessous), sinon None."""
    m = re.match(r'logiciels/([a-z-]+)/', rel)
    return m.group(1) if m and any(f == m.group(1) for f, _, _ in FICHES) else None


def est_logiciels(rel):
    return rel == '' or rel.startswith('logiciels/')


def lien(p, cible):
    return cible if cible.startswith('https://') else p + cible


def essai(rel):
    f = logiciel_de(rel)
    return f'{PRO}/essai?logiciel={f}' if f else f'{PRO}/essai'


def devis(rel, p, ancien):
    """Cible du devis de la page : celle déjà écrite (le contexte ?type= de la prestation), sinon le simulateur."""
    return ancien or p + 'estimer-mon-projet/'


def nav_bureau(rel, p):
    li_fiches = ''.join(f'\n            <li><a href="{p}logiciels/{f}/">{metier}<small>{nom}</small></a></li>' for f, nom, metier in FICHES)
    li_services = ''.join(f'\n            <li><a href="{p}{c}">{t}</a></li>' for c, t in SERVICES)
    li_res = ''.join(f'\n            <li><a href="{lien(p, c)}">{t}</a></li>' for c, t in RESSOURCES)
    return f'''<nav class="nav-bureau" aria-label="Navigation principale">
      <ul class="nav">
        <li class="nav-sous"><a href="{p}logiciels/">Logiciels</a>
          <ul class="sous-nav">
            <li><a href="{p}logiciels/#legantis-pro">Legantis Pro<small>7 logiciels, un seul compte</small></a></li>
            <li><a href="{p}logiciels/#comptabilite">Legantis Comptabilité<small>accès pilote</small></a></li>
            <li><a href="{p}logiciels/#stock">Legantis Stock<small>en préparation</small></a></li>
          </ul>
        </li>
        <li class="nav-sous"><a href="{p}#metiers">Métiers</a>
          <ul class="sous-nav sous-nav--metiers">{li_fiches}
          </ul>
        </li>
        <li><a href="{PRO}/tarifs">Tarifs</a></li>
        <li class="nav-sous"><a href="{DEMO_PRO}">Démonstrations</a>
          <ul class="sous-nav">
            <li><a href="{DEMO_PRO}">Legantis Pro<small>sans inscription</small></a></li>
            <li><a href="{DEMO_COMPTA}">Legantis Comptabilité<small>sans inscription</small></a></li>
            <li><a href="{p}realisations/">Projets sur mesure<small>démonstrations interactives</small></a></li>
          </ul>
        </li>
        <li class="nav-sous"><a href="{p}realisations/">Services</a>
          <ul class="sous-nav">{li_services}
          </ul>
        </li>
        <li class="nav-sous"><a href="{PRO}/aide">Ressources</a>
          <ul class="sous-nav">{li_res}
          </ul>
        </li>
        <li><a class="nav-connexion" href="{PRO}/">Connexion</a></li>
        <li><a class="langue" href="{p}en/" hreflang="en" lang="en">EN</a></li>
      </ul>
    </nav>'''


def barre_cta(rel, p, cible_devis):
    if est_logiciels(rel):
        return f'<a class="bouton bouton--petit barre-cta barre-cta--essai" href="{essai(rel)}">Essai gratuit<span class="cta-long">&nbsp;30&nbsp;jours</span></a>'
    return f'<a class="bouton bouton--petit barre-cta" href="{cible_devis}">Demander un devis gratuit</a>'


def menu_plein(rel, p, cible_devis):
    fiches = ''.join(f'\n        <li><a href="{p}logiciels/{f}/">{metier}</a></li>' for f, _, metier in FICHES)
    services = ''.join(f'\n        <li><a href="{p}{c}">{t}</a></li>' for c, t in SERVICES)
    res = ''.join(f'\n        <li><a href="{lien(p, c)}">{t}</a></li>' for c, t in RESSOURCES)
    if est_logiciels(rel):
        cta = f'<a class="bouton bouton--plein menu-essai" href="{essai(rel)}">Commencer mon essai gratuit <span class="fleche" aria-hidden="true">→</span></a>\n  <a class="bouton bouton--trait menu-devis" href="{cible_devis}">Projet sur mesure : demander un devis</a>'
    else:
        cta = f'<a class="bouton bouton--plein menu-devis" href="{cible_devis}">Demander un devis gratuit <span class="fleche" aria-hidden="true">→</span></a>\n  <a class="bouton bouton--trait menu-essai" href="{essai(rel)}">Essayer un logiciel 30 jours</a>'
    return f'''<nav id="menu" class="menu-plein" aria-label="Menu">
  <a class="menu-fermer" href="#!" aria-label="Fermer le menu"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" aria-hidden="true" focusable="false"><path d="M6 6l12 12M18 6L6 18"/></svg></a>
  <ul>
    <li style="--i:0"><a href="{p}logiciels/">Logiciels</a></li>
    <li style="--i:1"><a href="{p}#metiers">Métiers</a>
      <ul class="menu-sous">{fiches}
      </ul>
    </li>
    <li style="--i:2"><a href="{PRO}/tarifs">Tarifs</a></li>
    <li style="--i:3"><a href="{DEMO_PRO}">Démonstrations</a></li>
    <li style="--i:4"><a href="{p}realisations/">Services</a>
      <ul class="menu-sous">{services}
      </ul>
    </li>
    <li style="--i:5"><a href="{PRO}/aide">Ressources</a>
      <ul class="menu-sous">{res}
      </ul>
    </li>
    <li style="--i:6"><a href="{PRO}/">Connexion</a></li>
  </ul>
  {cta}
  <div class="menu-pied">
    <a href="mailto:contact@legantis.net">contact@legantis.net</a>
    <a href="{p}en/" hreflang="en" lang="en">English</a>
  </div>
</nav>'''


def colonne_logiciels(p, rel=''):
    f = logiciel_de(rel)
    li = ''.join(f'\n          <li><a href="{p}logiciels/{f}/">{nom}</a></li>' for f, nom, _ in FICHES)
    return f'''<div class="pied-logiciels">
        <h3>Logiciels</h3>
        <ul>{li}
          <li><a href="{PRO}/tarifs">Tarifs et abonnements</a></li>
          <li><a href="{DEMO_PRO + (f"?logiciel={f}" if f else "")}">Démonstration sans inscription</a></li>
          <li><a href="{essai(rel)}">Essai gratuit 30 jours</a></li>
        </ul>
      </div>'''


def reecrire(rel, h):
    p = '../' * rel.count('/')
    m = re.search(r'<a class="bouton bouton--petit barre-cta[^"]*" href="([^"]*)"', h)
    ancien = m.group(1) if m and 'estimer-mon-projet' in m.group(1) else None
    pied = re.search(r'<a class="pied-devis" href="([^"]*)"', h)
    cible = devis(rel, p, ancien or (pied.group(1) if pied else None))
    h = re.sub(r'<nav class="nav-bureau" aria-label="Navigation principale">.*?</nav>', lambda _: nav_bureau(rel, p), h, count=1, flags=re.S)
    # la barre garde sa cible propre quand elle n'est pas le devis commun (page d'arrivée /audit-gratuit/ : son formulaire #demande)
    barre = m.group(1) if m and not m.group(1).startswith(PRO) and 'estimer-mon-projet' not in m.group(1) else cible
    h = re.sub(r'<a class="bouton bouton--petit barre-cta[^"]*" href="[^"]*">(?:[^<]|<span class="cta-long">[^<]*</span>)*</a>', lambda _: barre_cta(rel, p, barre), h, count=1)
    h = re.sub(r'<nav id="menu" class="menu-plein" aria-label="Menu">.*?</nav>\n?(?=\s*<main|\s*$|\n)', lambda _: menu_plein(rel, p, cible) + '\n', h, count=1, flags=re.S)
    h = re.sub(r'\n      <div class="pied-logiciels">.*?</div>', '', h, flags=re.S)
    h = re.sub(r'(<div class="pied-colonnes">\s*<div class="pied-marque">.*?</div>)', lambda m_: m_.group(1) + '\n      ' + colonne_logiciels(p, rel), h, count=1, flags=re.S)
    h = h.replace('<p>Des applications web et mobiles sur mesure, conçues et développées à Casablanca. Devis gratuit et sans engagement.</p>',
                  '<p>Des logiciels de gestion prêts à l\'emploi et des applications sur mesure, conçus et développés à Casablanca.</p>')
    return h


def main():
    verifier = '--verifier' in sys.argv
    ecarts = 0
    for rel, chemin in sorted(pages()):
        h = open(chemin, encoding='utf-8').read()
        if '<nav class="nav-bureau"' not in h: continue
        n = reecrire(rel, h)
        if n != h:
            ecarts += 1
            if verifier: print('à jour ?', rel or 'accueil')
            else: open(chemin, 'w', encoding='utf-8').write(n)
    if verifier and ecarts: sys.exit(1)
    print(f'{ecarts} page(s) {"à réécrire" if verifier else "réécrite(s)"}')


if __name__ == '__main__':
    main()
