"""Éprouve les contrôles de la page Legantis Sign (/legantis-sign/, 25/12/2026) : chaque copie volontairement cassée doit faire échouer controles_site.py.
    python3 outils/sabotages_controles_sign.py      → « n sabotages détectés sur n » ; code de sortie 1 si l'un survit."""
import concurrent.futures, os, shutil, subprocess, sys, tempfile
RAC = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
F, L = 'site/legantis-sign/index.html', 'site/logiciels/index.html'
CH = '<p class="chapeau">'
T = [
    ('état « en développement » retiré', F, 'En développement, pas encore ouvert</p>', 'Disponible</p>', 'mention obligatoire absente'),
    ('« documents fictifs » retiré', F, 'sur des documents fictifs. Voici', 'sur des documents. Voici', 'mention obligatoire absente'),
    ('« rien n\'est analysé » retiré', F, 'rien n\'est analysé sur cette page', 'tout est analysé sur cette page', 'mention obligatoire absente'),
    ('agrément nié retiré', F, 'Legantis n\'est pas un prestataire agréé par la DGSSI', 'Legantis suit la DGSSI', 'mention obligatoire absente'),
    ('agrément affirmé', F, CH, CH + 'Un service agréé. ', 'agrément ou conformité affirmé (texte)'),
    ('conformité affirmée dans la description', F, '<meta name="description" content="', '<meta name="description" content="Conforme. ', 'agrément ou conformité affirmé (en-tête)'),
    ('signature qualifiée', F, CH, CH + 'Signature qualifiée. ', '« qualifié » sans « non »'),
    ('valeur juridique', F, CH, CH + 'Une signature à valeur juridique. ', 'valeur juridique affirmée'),
    ('montant', F, CH, CH + 'Dès 99 MAD. ', 'offre commerciale'),
    ('dépôt de fichier', F, '<div class="essai">', '<div class="essai"><input type="file" name="pdf">', 'ni fichier ni saisie'),
    ('formulaire', F, '<div class="essai">', '<form action="/x"></form><div class="essai">', 'ni fichier ni saisie'),
    ('lien vers un autre site', F, 'https://www.dgssi.gov.ma/fr/prestations', 'https://dgssi.example/fr/prestations', 'lien inattendu'),
    ('JSON-LD de logiciel ouvert', F, '"@type": "Brand"', '"@type": "SoftwareApplication"', 'JSON-LD qui présente une offre'),
    ('échec présenté comme réussi', F, 'cachet--echec"><b>Contrôles en échec</b>', 'cachet--reussi"><b>Contrôles réussis</b>', 'le cachet ne correspond pas'),
    ('compte du cachet faux', F, '<span>4 sur 8 vérifiés</span>', '<span>8 sur 8 vérifiés</span>', 'le cachet ne correspond pas'),
    ('état écrit différent de la ligne', F, '<span class="rapport-etat">Échec</span>', '<span class="rapport-etat">Vérifié</span>', 'chacune avec son état écrit'),
    ('ligne en échec sous un verdict réussi', F, '<li class="rapport-ligne rapport-ligne--verifie">', '<li class="rapport-ligne rapport-ligne--echec">', 'réussi » avec un contrôle non établi'),
    ('ligne retirée', F, '<li class="rapport-ligne rapport-ligne--absent">', '<li class="retiree">', 'huit lignes attendues'),
    ('rapport retiré', F, '<article class="rapport" id="rapport-5"', '<article class="autre" id="rapport-5"', 'cinq documents et cinq rapports'),
    ('mention (TEST) retirée', F, ' (TEST)', '', 'sans la mention (TEST)'),
    ('ligne retirée de « En préparation »', L, ' id="sign"', '', 'absent de « En préparation »'),
]
def essai(cas):
    nom, chemin, ancien, nouveau, attendu = cas
    t = tempfile.mkdtemp()
    try:
        for d in ('site', 'worker/src', 'outils', 'config'): shutil.copytree(f'{RAC}/{d}', f'{t}/{d}')
        s = open(f'{t}/{chemin}', encoding='utf8').read()
        if ancien not in s: return nom, False, 'motif introuvable : sabotage muet'
        open(f'{t}/{chemin}', 'w', encoding='utf8').write(s.replace(ancien, nouveau, 1))
        r = subprocess.run([sys.executable, f'{t}/outils/controles_site.py', f'{t}/site'], capture_output=True, text=True)
        return nom, r.returncode == 1 and attendu in r.stdout, r.stdout[-300:]
    finally: shutil.rmtree(t)
with concurrent.futures.ThreadPoolExecutor(4) as ex: R = list(ex.map(essai, T))
for nom, ok, sortie in R: print('✓ détecté' if ok else '✗ SURVIT', nom, '' if ok else sortie)
n = sum(ok for _, ok, _ in R)
print(n, 'sabotages détectés sur', len(T)); sys.exit(0 if n == len(T) else 1)
