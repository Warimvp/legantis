"""Éprouve les contrôles du guide « Digitaliser un garage au Maroc » (/logiciels/auto/digitaliser-garage-maroc/, 01/01/2027) : chaque copie volontairement
cassée doit faire échouer controles_site.py avec le message attendu.
    python3 outils/sabotages_controles_garage.py      → « n sabotages détectés sur n » ; code de sortie 1 si l'un survit."""
import os, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
RAC = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
G = 'site/logiciels/auto/digitaliser-garage-maroc/index.html'
CHAPEAU = '<p class="chapeau">'


def controle(t):
    return subprocess.run([sys.executable, t + '/outils/controles_site.py', t + '/site'], capture_output=True, text=True)


def copie():
    t = tempfile.mkdtemp()
    for d in ('site', 'worker/src', 'outils', 'config'): shutil.copytree(RAC + '/' + d, t + '/' + d)
    return t


def essai(nom, fichier, ancien, nouveau, attendu):
    t = copie(); p = t + '/' + fichier; s = open(p, encoding='utf-8').read()
    assert ancien in s, (nom, 'introuvable')
    open(p, 'w', encoding='utf-8').write(s.replace(ancien, nouveau))
    r = controle(t); ok = r.returncode == 1 and attendu in r.stdout
    print('✓ détecté' if ok else '✗ SURVIT', nom, '' if ok else r.stdout[-300:]); shutil.rmtree(t)
    return ok


T = [
    ('fiche Auto sans lien', 'site/logiciels/auto/index.html', 'href="digitaliser-garage-maroc/"', 'href="../"', 'aucun lien vers son guide digitaliser-garage-maroc/'),
    ('accueil sans lien', 'site/index.html', 'href="logiciels/auto/digitaliser-garage-maroc/"', 'href="logiciels/auto/"', 'section Ressources sans lien vers le guide logiciels/auto/digitaliser-garage-maroc/'),
    ('guide voisin sans lien', 'site/logiciels/auto/ordre-de-reparation-garage/index.html', 'href="../digitaliser-garage-maroc/"', 'href="../"', 'guides du garage non reliés'),
    ('sans renvoi au guide voisin', G, 'href="../ordre-de-reparation-garage/"', 'href="../"', 'guides du garage non reliés'),
    ('absent du sitemap', 'site/sitemap.xml', 'logiciels/auto/digitaliser-garage-maroc/', 'logiciels/auto/digitaliser/', 'guides des logiciels du sitemap'),
    ('plan Excel introuvable', G, 'href="plan-passage-au-logiciel-garage.xlsx"', 'href="plan.xlsx"', 'modèle plan.xlsx introuvable'),
    ('démonstration d\'un autre logiciel', G, 'demo?logiciel=auto', 'demo?logiciel=btp', 'lien de démonstration vers un autre logiciel'),
    ('essai sans le logiciel', G, 'essai?logiciel=auto', 'essai', 'pas de lien d\'essai'),
    ('loi 09-08 sans lien', G, 'Loi-09-08-Fr.pdf', 'loi.pdf', 'source de la CNDP absente (Loi-09-08-Fr.pdf)'),
    ('délibération sans lien', G, 'deliberation-n-32-2015-13-02-2015.pdf', 'd.pdf', 'source de la CNDP absente (deliberation'),
    ('sources sans date', G, 'Sources, consultées le 01/01/2027', 'Sources', 'sources officielles non datées'),
    ('limite de la facture retirée', G, "n'émet pas la facture", 'prépare la facture', "limite absente « n'émet pas la facture »"),
    ('stock de pièces promis', G, 'Il ne gère pas le stock de pièces', 'Il gère le stock de pièces', 'limite absente « ne gère pas le stock de pièces »'),
    ('stock promis ailleurs', G, CHAPEAU, CHAPEAU + 'Le logiciel gère votre stock. ', 'stock promis, statistique ou superlatif'),
    ('limite des SMS retirée', G, "Il n'envoie ni SMS ni e-mail", 'Il envoie SMS et e-mail', "limite absente « n'envoie ni SMS"),
    ('hors ligne promis', G, 'Il ne fonctionne pas sans connexion', 'Il fonctionne sans connexion', 'limite absente « ne fonctionne pas sans connexion »'),
    ('réservation en ligne promise', G, 'Le client ne réserve pas lui-même', 'Le client réserve lui-même', 'limite absente « ne réserve pas lui-même »'),
    ('liens de suivi annoncés dans la démo', G, "Les liens de suivi n'y fonctionnent pas", 'Les liens de suivi y fonctionnent', 'limite absente « Les liens de suivi'),
    ('avis juridique suggéré', G, "ce guide n'est pas un avis juridique", 'guide juridique', "limite absente « n'est pas un avis juridique »"),
    ('statistique', G, CHAPEAU, CHAPEAU + 'Gain de temps de 30&nbsp;%. ', 'stock promis, statistique ou superlatif'),
    ('superlatif', G, CHAPEAU, CHAPEAU + 'Le meilleur logiciel de garage. ', 'stock promis, statistique ou superlatif'),
    ('montant', G, CHAPEAU, CHAPEAU + 'Comptez 99 DH par mois. ', 'montant écrit dans le guide'),
    ('conformité promise', G, CHAPEAU, CHAPEAU + 'Un garage conforme à la loi. ', 'conformité non validée'),
    ('hébergement au Maroc', G, CHAPEAU, CHAPEAU + 'Données hébergées au Maroc. ', 'hébergement au Maroc'),
]
t = copie(); temoin = controle(t); shutil.rmtree(t)   # la copie intacte doit passer, sinon les détections ne prouvent rien
if temoin.returncode: print('✗ la copie intacte échoue déjà :', temoin.stdout[-600:]); sys.exit(1)
n = sum(ThreadPoolExecutor(4).map(lambda x: essai(*x), T)); print(n, 'sabotages détectés sur', len(T)); sys.exit(0 if n == len(T) else 1)
