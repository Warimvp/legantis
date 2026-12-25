"""Éprouve les contrôles des guides métier des fiches Legantis Pro (/logiciels/<fiche>/<guide>/, 13/12/2026) : chaque copie volontairement cassée
de site/ doit faire échouer controles_site.py avec le message attendu.
    python3 outils/sabotages_controles_guides.py      → « n sabotages détectés sur n » ; code de sortie 1 si l'un survit."""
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
S='site/logiciels/syndic/repartition-charges-copropriete/index.html'
I='site/logiciels/immobilier/quittance-de-loyer-maroc/index.html'
R='site/logiciels/rh/gestion-des-conges-maroc/index.html'
T=[
 ('guide sans lien vers sa fiche',S,'href="../"','href="../../"','pas de lien vers sa fiche ../',True),
 ('fiche sans lien vers son guide','site/logiciels/syndic/index.html','href="repartition-charges-copropriete/"','href="../"','aucun lien vers son guide repartition-charges-copropriete/',True),
 ('démo d\'un autre logiciel',I,'demo?logiciel=immobilier','demo?logiciel=syndic','lien de démonstration vers un autre logiciel',True),
 ('guide sans lien d\'essai',R,'https://pro.legantis.net/essai?logiciel=rh','https://pro.legantis.net/','pas de lien d\'essai',True),
 ('modèle Excel introuvable',S,'href="modele-repartition-charges-copropriete.xlsx"','href="modele-charges.xlsx"','modèle modele-charges.xlsx introuvable',True),
 ('lien du modèle sans download',I,'.xlsx" download>','.xlsx">','pas de lien de téléchargement',True),
 ('sources sans date de consultation',R,'consultée le 13/12/2026','consultée récemment','sources officielles non datées'),
 ('sources sans lien officiel',S,'.gov.ma/','.example.org/','sources officielles non datées',True),
 ('JSON-LD FAQPage',I,'"@type": "Article",','"@type": "FAQPage",','JSON-LD avec avis, note, offre ou FAQPage'),
 ('fil JSON-LD sans la fiche',R,'"item": "https://legantis.net/logiciels/rh/"','"item": "https://legantis.net/logiciels/"','fil d\'Ariane JSON-LD'),
 ('montant dans un guide',S,'<p class="chapeau">','<p class="chapeau">Le logiciel coûte 99 DH par mois. ','montant écrit dans le guide'),
 ('guide qui promet la conformité',I,'<p class="chapeau">','<p class="chapeau">Modèle conforme à la loi. ','conformité non validée'),
 ('guide RH sans « sans module de paie »',R,'sans module de paie','avec paie à venir','guide RH sans « sans module de paie »',True),
 ('guide retiré du sitemap','site/sitemap.xml','<loc>https://legantis.net/logiciels/rh/gestion-des-conges-maroc/</loc>','<loc>https://legantis.net/logiciels/rh/</loc>','guides des logiciels du sitemap'),
 ('second guide pour la même fiche (cannibalisation)','site/sitemap.xml','<loc>https://legantis.net/logiciels/rh/gestion-des-conges-maroc/</loc>','<loc>https://legantis.net/logiciels/rh/conges-payes-maroc/</loc>','guides des logiciels du sitemap'),
]
n=sum(essai(*t) for t in T); print(n,'sabotages détectés sur',len(T)); sys.exit(0 if n==len(T) else 1)
