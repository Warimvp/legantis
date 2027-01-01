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
 ('page anglaise avec un montant','site/en/business-software-morocco/index.html','<p class="chapeau">','<p class="chapeau">From 99 MAD. ','montant écrit dans la page'),
 ('page arabe, démonstration dans une autre langue','site/ar/business-software-morocco/index.html','langue?l=ar&amp;retour=/demo%3Flogiciel%3Drh"','langue?l=fr&amp;retour=/demo%3Flogiciel%3Drh"','pas de démonstration de rh dans la langue'),
 ('page anglaise sans « No payroll »','site/en/business-software-morocco/index.html','No payroll','Payroll','ne fait pas la paie'),
 ('page arabe sans lien vers une fiche','site/ar/business-software-morocco/index.html','href="../../logiciels/syndic/"','href="../../logiciels/"','pas de lien vers la fiche syndic'),
 ('carte sans TTC mensuel',F,'<p class="pro-abo-ttc">soit 298,80&nbsp;MAD&nbsp;TTC/mois</p>','','carte Business sans son TTC mensuel'),
 ('TTC mensuel recalculé autrement',F,'soit 118,80&nbsp;MAD&nbsp;TTC/mois','soit 118,8&nbsp;MAD&nbsp;TTC/mois','carte Essentiel sans son TTC mensuel'),
 ('carte sans TTC annuel',F,' (5&nbsp;988&nbsp;MAD&nbsp;TTC)','','carte Intégral sans son TTC annuel'),
 ('accueil sans TTC','site/index.html','<p class="pro-abo-ttc">soit 598,80&nbsp;MAD&nbsp;TTC/mois</p>','','carte Intégral sans son TTC mensuel'),
 ('fiche sans lien vers les tarifs',F,'href="https://pro.legantis.net/tarifs"','href="https://pro.legantis.net/"','pas de lien vers https://pro.legantis.net/tarifs',True),
 ('fiche sans section des limites',F,'id="limites"','id="restrictions"','section #limites absente'),
 ('fiche avec un montant',F,'<p class="chapeau">','<p class="chapeau">Dès 199 MAD par mois. ','montant écrit dans la fiche'),
 ('fiche qui se dit conforme',F,'<p class="chapeau">','<p class="chapeau">Logiciel conforme. ','conformité non validée'),
 ('JSON-LD avec une note',F,'"@type": "Brand",','"@type": "Brand", "aggregateRating": {"@type": "AggregateRating", "ratingValue": "5", "reviewCount": "12"},','JSON-LD avec avis, note ou offre'),
 ('JSON-LD SoftwareApplication sans offre',F,'"@type": "Brand",','"@type": "SoftwareApplication",','JSON-LD avec avis, note ou offre'),
 ('fiche RH sans « sans module de paie »','site/logiciels/rh/index.html','ans module de paie','ans paie intégrée','sans dire « sans module de paie »',True),
 ('lien vers un sous-domaine inconnu',F,'bouton--grand" href="https://pro.legantis.net/essai?logiciel=auto"','bouton--grand" href="https://stock.legantis.net/"','lien inattendu'),
 ('page pilier sans lien vers une fiche','site/logiciels/index.html','<a href="syndic/">','<a href="https://pro.legantis.net/">','aucun lien vers la fiche syndic/'),
 ('fiche retirée du sitemap','site/sitemap.xml','  <url>\n    <loc>https://legantis.net/logiciels/btp/</loc>','  <url>\n    <loc>https://legantis.net/logiciels/</loc>','fiches logiciels du sitemap'),
 ('barre d\'une fiche : essai sans le logiciel',F,'barre-cta barre-cta--essai" href="https://pro.legantis.net/essai?logiciel=auto"','barre-cta barre-cta--essai" href="https://pro.legantis.net/essai"','lien « barre-cta »'),
 ('barre de l\'accueil revenue au devis','site/index.html','barre-cta barre-cta--essai" href="https://pro.legantis.net/essai"','barre-cta" href="estimer-mon-projet/"','lien « barre-cta »'),
 ('barre de /audit-gratuit/ sans son formulaire','site/audit-gratuit/index.html','barre-cta" href="#demande"','barre-cta" href="../estimer-mon-projet/"','lien « barre-cta »'),
 # Parcours commercial (15/12/2026) : le visiteur ne perd jamais son choix
 ('appel final de la fiche vers l\'accueil du portail',F,'bouton--grand" href="https://pro.legantis.net/essai?logiciel=auto"','bouton--grand" href="https://pro.legantis.net/"','accueil général du portail'),
 ('essai de la fiche vers un autre logiciel',F,'bouton--plein" href="https://pro.legantis.net/essai?logiciel=auto">Essayer 30 jours','bouton--plein" href="https://pro.legantis.net/essai?logiciel=btp">Essayer 30 jours','perd le choix du logiciel'),
 ('« Choisir mon abonnement » revenu à l\'ancre de la page',F,'href="https://pro.legantis.net/tarifs?logiciel=auto">Choisir mon abonnement','href="#abonnements">Choisir mon abonnement','« Choisir mon abonnement » ne mène pas'),
 ('« Composer mon abonnement » sans le logiciel',F,'href="https://pro.legantis.net/tarifs?logiciel=auto">Composer mon abonnement','href="https://pro.legantis.net/tarifs">Composer mon abonnement','« Composer mon abonnement » ne mène pas'),
 ('tarifs de la fiche Auto avec un autre logiciel',F,'href="https://pro.legantis.net/tarifs?logiciel=auto">Choisir mon abonnement','href="https://pro.legantis.net/tarifs?logiciel=btp">Choisir mon abonnement','tarifs d\'un autre choix'),
 ('essai de la fiche sans logiciel',F,'bouton--plein" href="https://pro.legantis.net/essai?logiciel=auto">Essayer 30 jours','bouton--plein" href="https://pro.legantis.net/essai">Essayer 30 jours','perd le choix du logiciel'),
 ('démo d\'un autre logiciel dans le corps de la fiche (la navigation retirée n\'aveugle pas)',F,'demo?logiciel=auto">Voir la démo','demo?logiciel=btp">Voir la démo','lien de démonstration vers un autre logiciel'),
 ('montant hors des blocs Pro sur une fiche',F,'<p class="metier-prix fiche-prix">','<p class="metier-prix fiche-prix">Remise : 79 MAD. ','montant écrit dans la fiche'),
 ('ancre #stock retirée de /logiciels/','site/logiciels/index.html','<li class="epreuve" id="stock">','<li class="epreuve">','ancre #stock absente'),
 ('accueil : compteur des logiciels faux','site/index.html','<span class="n" style="--n:7">7</span></span><span class="chiffre-l">logiciels sur un seul compte','<span class="n" style="--n:6">6</span></span><span class="chiffre-l">logiciels sur un seul compte','compteur des logiciels'),
 ('accueil : un chiffre d\'usage hors bloc Pro reste refusé (Joutia)','site/index.html','<p class="metier-probleme">','<p class="metier-probleme">Plus de 3 000 utilisateurs. ','chiffre d\'utilisation'),
 ('accueil : montant Pro hors bloc','site/index.html','<p class="metier-prix">','<p class="metier-prix">Promo 79 MAD. ','non validé dans config/commercial.json'),
 ('accueil sans lien vers la page des logiciels','site/index.html','href="logiciels/"','href="logiciels/#compte"','aucun lien vers logiciels/',True),
 ('Joutia : chiffre d\'utilisation','site/etude-de-cas-joutia/index.html','Nous ne publions aucun chiffre d\'utilisation.','Plus de 2 000 utilisateurs actifs.','chiffre d\'utilisation'),
 ('Joutia : protection acheteurs','site/etude-de-cas-joutia/index.html','<p>L\'acheteur et le vendeur discutent','<p>Protection acheteurs incluse. L\'acheteur et le vendeur discutent','« protection acheteurs »'),
 ('Joutia : conçue par Legantis','site/etude-de-cas-joutia/index.html','<p>L\'application iPhone, l\'application Android et le site web.</p>','<p>Conçue par Legantis pour iPhone, Android et le web.</p>','« conçu par Legantis »'),
 ('Joutia : App Store hors du Maroc','site/etude-de-cas-joutia/index.html','https://apps.apple.com/ma/app/joutia/','https://apps.apple.com/app/joutia/','hors de la boutique marocaine',True),
 # Fiche E-Doc et « GED » (01/01/2027)
 ('E-Doc : titre sans « GED »','site/logiciels/e-doc/index.html','<title>Logiciel de GED','<title>Logiciel de documents','titre sans « GED »'),
 ('E-Doc : description sans « GED »','site/logiciels/e-doc/index.html','content="Logiciel de gestion électronique des documents (GED)','content="Logiciel de gestion électronique des documents','description sans « GED »'),
 ('E-Doc : h1 sans « GED »','site/logiciels/e-doc/index.html','<h1 id="titre">Logiciel de GED','<h1 id="titre">Logiciel','h1 sans « GED »'),
 ('E-Doc : confusion avec le portail d\'une école','site/logiciels/e-doc/index.html','Il n\'est lié ni au portail d\'une école','Il remplace le portail d\'une école','pas le portail d\'une école'),
 ('E-Doc : absence d\'OCR effacée','site/logiciels/e-doc/index.html','OCR','recherche','absence d\'OCR',True),
 # Application terrain d'Intervention (18/12/2026)
 ('Intervention : application terrain retirée','site/logiciels/intervention/index.html','<h3>Application terrain</h3>','<h3>Saisie mobile</h3>','application terrain hors ligne absente'),
 ('Intervention : FAQ revenue à « ni de mode hors ligne »','site/logiciels/intervention/index.html','sans rien installer.','sans rien installer, ni de mode hors ligne.','pas de mode hors ligne'),
 ('Intervention : limite revenue à « pas d\'application hors ligne »','site/logiciels/intervention/index.html','pas de version à installer sur Windows. Sans réseau','pas de version à installer sur Windows, pas d\'application hors ligne. Sans réseau','pas de mode hors ligne'),
 ('accueil : FAQ revenue à « ni d\'application hors ligne »','site/index.html','Il n\'existe pas de version à installer sur Windows. Sans réseau','Il n\'existe pas de version à installer sur Windows ni d\'application hors ligne. Sans réseau','aucune application hors ligne'),
]
n=sum(essai(*t) for t in T); print(n,'sabotages détectés sur',len(T)); sys.exit(0 if n==len(T) else 1)
