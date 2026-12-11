"""Éprouve les contrôles des fiches Legantis Pro (/logiciels/<application>/, 11/12/2026) : chaque copie volontairement cassée de site/ doit faire échouer controles_site.py.
    python3 outils/sabotages_controles_logiciels.py      → « n sabotages détectés sur n » ; code de sortie 1 si l'un survit."""
import shutil,subprocess,sys,os,tempfile
RAC=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'))
def essai(nom, fichier, ancien, nouveau, attendu, tous=False):
    t=tempfile.mkdtemp()
    for d in ('site','worker/src','outils','config'): shutil.copytree(RAC+'/'+d,t+'/'+d)
    p=t+'/'+fichier; s=open(p,encoding='utf8').read()
    assert s.count(ancien)>=1,(nom,'introuvable')
    open(p,'w',encoding='utf8').write(s.replace(ancien,nouveau) if tous else s.replace(ancien,nouveau,1))
    r=subprocess.run([sys.executable,t+'/outils/controles_site.py',t+'/site'],capture_output=True,text=True)
    ok = r.returncode==1 and attendu in r.stdout
    print(('✓ détecté' if ok else '✗ SURVIT'),nom, '' if ok else r.stdout[-300:])
    shutil.rmtree(t)
    return ok
F='site/logiciels/auto/index.html'
T=[
 ('fiche sans lien vers les tarifs',F,'href="https://pro.legantis.net/tarifs"','href="https://pro.legantis.net/"','pas de lien vers https://pro.legantis.net/tarifs',True),
 ('fiche sans section des limites',F,'id="limites"','id="restrictions"','section #limites absente'),
 ('fiche avec un montant',F,'<p class="chapeau">','<p class="chapeau">Dès 199 MAD par mois. ','montant écrit dans la fiche'),
 ('fiche qui se dit conforme',F,'<p class="chapeau">','<p class="chapeau">Logiciel conforme. ','conformité non validée'),
 ('JSON-LD avec une note',F,'"@type": "Brand",','"@type": "Brand", "aggregateRating": {"@type": "AggregateRating", "ratingValue": "5", "reviewCount": "12"},','JSON-LD avec avis, note ou offre'),
 ('JSON-LD SoftwareApplication sans offre',F,'"@type": "Brand",','"@type": "SoftwareApplication",','JSON-LD avec avis, note ou offre'),
 ('fiche RH sans « sans module de paie »','site/logiciels/rh/index.html','ans module de paie','ans paie intégrée','sans dire « sans module de paie »',True),
 ('lien vers un sous-domaine inconnu',F,'href="https://pro.legantis.net/"','href="https://stock.legantis.net/"','lien inattendu'),
 ('page pilier sans lien vers une fiche','site/logiciels/index.html','<a href="syndic/">','<a href="https://pro.legantis.net/">','aucun lien vers la fiche syndic/'),
 ('fiche retirée du sitemap','site/sitemap.xml','  <url>\n    <loc>https://legantis.net/logiciels/btp/</loc>','  <url>\n    <loc>https://legantis.net/logiciels/</loc>','fiches logiciels du sitemap'),
 ('bouton de barre à la mauvaise profondeur',F,'class="bouton bouton--petit barre-cta" href="../../estimer-mon-projet/?type=logiciel"','class="bouton bouton--petit barre-cta" href="../estimer-mon-projet/?type=logiciel"','lien « barre-cta »'),
 ('accueil sans lien vers la page des logiciels','site/index.html','href="logiciels/"','href="logiciels/#compte"','aucun lien vers logiciels/',True),
 ('Joutia : chiffre d\'utilisation','site/etude-de-cas-joutia/index.html','Nous ne publions aucun chiffre d\'utilisation.','Plus de 2 000 utilisateurs actifs.','chiffre d\'utilisation'),
 ('Joutia : protection acheteurs','site/etude-de-cas-joutia/index.html','<p>L\'acheteur et le vendeur discutent','<p>Protection acheteurs incluse. L\'acheteur et le vendeur discutent','« protection acheteurs »'),
 ('Joutia : conçue par Legantis','site/etude-de-cas-joutia/index.html','<p>L\'application iPhone, l\'application Android et le site web.</p>','<p>Conçue par Legantis pour iPhone, Android et le web.</p>','« conçu par Legantis »'),
 ('Joutia : App Store hors du Maroc','site/etude-de-cas-joutia/index.html','https://apps.apple.com/ma/app/joutia/','https://apps.apple.com/app/joutia/','hors de la boutique marocaine',True),
]
n=sum(essai(*t) for t in T); print(n,'sabotages détectés sur',len(T)); sys.exit(0 if n==len(T) else 1)
