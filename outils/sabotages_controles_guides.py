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
Y='site/logiciels/syndic/choisir-logiciel-syndic/index.html'
I='site/logiciels/immobilier/quittance-de-loyer-maroc/index.html'
R='site/logiciels/rh/gestion-des-conges-maroc/index.html'
A='site/logiciels/auto/ordre-de-reparation-garage/index.html'
B='site/logiciels/intervention/bon-d-intervention/index.html'
W='site/logiciels/btp/attachement-de-travaux-maroc/index.html'
D='site/cahier-des-charges-site-web-application/index.html'
C='site/shopify-woocommerce-ou-sur-mesure-maroc/index.html'
T=[
 ('choix syndic : fiche sans lien','site/logiciels/syndic/index.html','href="choisir-logiciel-syndic/"','href="../"','aucun lien vers son guide choisir-logiciel-syndic/',True),
 ('choix syndic : accueil sans lien','site/index.html','href="logiciels/syndic/choisir-logiciel-syndic/"','href="logiciels/syndic/"','section Ressources sans lien vers le guide logiciels/syndic/choisir',True),
 ('choix syndic : grille introuvable',Y,'href="grille-choix-logiciel-syndic.xlsx"','href="grille.xlsx"','modèle grille.xlsx introuvable',True),
 ('choix syndic : prix d\'un éditeur',Y,'tarifs publiés selon le nombre de lots'.capitalize(),'Tarif de 100 DH par mois','montant écrit',False),
 ('choix syndic : seuil répété hors du texte officiel',Y,'Un tableur peut préparer','À 200&nbsp;000&nbsp;dirhams, un tableur peut préparer','montant écrit',False),
 ('choix syndic : seuil faussé',Y,'Jusqu\'à 200&nbsp;000','Jusqu\'à 250&nbsp;000','montant écrit',False),
 ('choix syndic : concurrent dans le titre',Y,'<title>Choisir un logiciel','<title>Syndy ou autre : choisir un logiciel','nom d\'un concurrent (Syndy)',False),
 ('choix syndic : concurrent dans le h1',Y,'un logiciel de syndic au&nbsp;Maroc</h1>','un logiciel comme Syndic Connect</h1>','nom d\'un concurrent (Syndic Connect)',False),
 ('choix syndic : affirmé au lieu d\'annoncé',Y,'<h3>Syndic360</h3><p>Annonce la','<h3>Syndic360</h3><p>Offre la','Syndic360 décrit sans « Annonce »',False),
 ('choix syndic : éditeur retiré',Y,'<h3>SyndicApp</h3>','<h3>Autre</h3>','éditeurs absents, en trop',False),
 ('choix syndic : « non essayé » retiré',Y,'Nous n\'avons essayé aucun de ces logiciels','Nous avons comparé ces logiciels','non dits « non essayés »',False),
 ('choix syndic : limites retirées',Y,'Pas de comptabilité du syndicat','Comptabilité du syndicat','limites de Legantis Syndic absentes',False),
 ('choix syndic : limite du reçu retirée',Y,', ni reçu ou appel de fonds en PDF','','limite « reçu »',False),
 ('choix syndic : limite de l\'export retirée',Y,', et sans les pièces jointes','','limite « export »',False),
 ('choix syndic : intérêt caché',Y,'nous avons donc un intérêt dans cette comparaison','nous sommes neutres','sans notre intérêt écrit',False),
 ('choix syndic : superlatif',Y,'Sept essais à faire','Le meilleur logiciel : sept essais à faire','superlatif',False),
 ('choix syndic : source d\'éditeur retirée',Y,'SyndicApp (<a href="https://syndicapp.ma/">accueil</a>)','SyndicApp','sans sources officielles datées',False),
 ('choix syndic : conformité promise',Y,'Il contrôle la somme','Conforme à la loi, il contrôle la somme','conformité non validée',False),
 ('guide Auto : fiche sans lien','site/logiciels/auto/index.html','href="ordre-de-reparation-garage/"','href="../"','aucun lien vers son guide ordre-de-reparation-garage/',True),
 ('guide Auto : modèle introuvable',A,'href="modele-ordre-de-reparation.xlsx"','href="modele.xlsx"','modèle modele.xlsx introuvable',True),
 ('accueil sans le guide Auto','site/index.html','href="logiciels/auto/ordre-de-reparation-garage/"','href="logiciels/auto/"','section Ressources sans lien vers le guide logiciels/auto/',True),
 ('guide Intervention : fiche sans lien','site/logiciels/intervention/index.html','href="bon-d-intervention/"','href="../"','aucun lien vers son guide bon-d-intervention/',True),
 ('guide Intervention : modèle introuvable',B,'href="modele-bon-d-intervention.xlsx"','href="modele.xlsx"','modèle modele.xlsx introuvable',True),
 ('guide Intervention : démo d\'un autre logiciel',B,'demo?logiciel=intervention','demo?logiciel=auto','lien de démonstration vers un autre logiciel',True),
 ('accueil sans le guide Intervention','site/index.html','href="logiciels/intervention/bon-d-intervention/"','href="logiciels/intervention/"','section Ressources sans lien vers le guide logiciels/intervention/',True),
 ('guide BTP : fiche sans lien','site/logiciels/btp/index.html','href="attachement-de-travaux-maroc/"','href="../"','aucun lien vers son guide attachement-de-travaux-maroc/',True),
 ('guide BTP : modèle introuvable',W,'href="modele-attachement-de-travaux.xlsx"','href="modele.xlsx"','modèle modele.xlsx introuvable',True),
 ('guide BTP : démo d\'un autre logiciel',W,'demo?logiciel=btp','demo?logiciel=auto','lien de démonstration vers un autre logiciel',True),
 ('accueil sans le guide BTP','site/index.html','href="logiciels/btp/attachement-de-travaux-maroc/"','href="logiciels/btp/"','section Ressources sans lien vers le guide logiciels/btp/',True),
 ('comparatif : sources sans date',C,'consultées le 01/01/2027','consultées récemment','comparatif sans sources officielles datées',True),
 ('comparatif : source officielle retirée',C,'https://help.shopify.com/','https://exemple.org/','comparatif sans sources officielles datées',True),
 ('comparatif : marques non attribuées',C,'sans lien avec Legantis','citées ici','comparatif sans la mention des marques',True),
 ('comparatif : intérêt tu',C,'nous avons donc un intérêt dans cette comparaison','nous sommes neutres','comparatif sans notre intérêt écrit',True),
 ('comparatif : prix d\'un tiers',C,'<p class="chapeau">','<p class="chapeau">Shopify coûte 29 dollars. ','montant écrit dans un comparatif'),
 ('comparatif : superlatif',C,'<p class="chapeau">','<p class="chapeau">Notre boutique est la meilleure. ','superlatif ou dénigrement'),
 ('comparatif : logo d\'un tiers',C,'<p class="chapeau">','<img src="../assets/partage.png" alt="Shopify"><p class="chapeau">','image dans un comparatif'),
 ('cahier des charges : document introuvable',D,'href="exemple-cahier-des-charges-site-web.docx"','href="exemple.docx"','documents Word proposés',True),
 ('cahier des charges : lien sans download',D,'.docx" download>','.docx">','documents Word proposés',True),
 ('cahier des charges : source officielle retirée',D,'https://www.wipo.int/','https://example.org/','sans sources officielles datées',True),
 ('cahier des charges : date de consultation retirée',D,'Sources, consultées le 01/01/2027','Sources','sans sources officielles datées'),
 ('cahier des charges : exemples présentés comme réels',D,'Les deux entreprises sont fictives','Ces deux entreprises nous ont choisis','exemples non signalés comme fictifs'),
 ('cahier des charges : renvoi au juriste retiré',D,"ne remplace pas l'avis d'un juriste",'suffit','sans renvoi au juriste'),
 ('cahier des charges : montant',D,'<p class="chapeau">','<p class="chapeau">Comptez 9 000 DH. ','montant écrit dans le cahier des charges'),
 ('cahier des charges : conformité promise',D,'<p class="chapeau">','<p class="chapeau">Modèle conforme à la loi. ','conformité non validée écrit dans le cahier'),
 ('cahier des charges : JSON-LD FAQPage',D,'"@type": "Article"','"@type": "FAQPage"','JSON-LD du cahier des charges'),
 ('cahier des charges : accueil sans lien','site/index.html','href="cahier-des-charges-site-web-application/"','href="prix-site-web-maroc/"','aucun lien vers le guide cahier-des-charges',True),
 ('cahier des charges : prestation sans lien','site/application-mobile-casablanca/index.html','href="../cahier-des-charges-site-web-application/"','href="../prix-site-web-maroc/"','aucun lien vers le guide cahier-des-charges',True),
 ('marketplace : section retirée','site/e-commerce-marketplace-maroc/index.html','id="marketplace"','id="place"','section #marketplace absente'),
 ('marketplace : loi 103-12 sans source officielle','site/e-commerce-marketplace-maroc/index.html','https://adala.justice.gov.ma/api/uploads/2024/03/15/','https://example.org/','loi 103-12 citée sans lien officiel'),
 ('marketplace : loi 31-08 sans source officielle','site/e-commerce-marketplace-maroc/index.html','https://adala.justice.gov.ma/api/uploads/2024/03/01/','https://example.org/','loi 31-08 citée sans lien officiel'),
 ('marketplace : date de lecture retirée','site/e-commerce-marketplace-maroc/index.html','lus le 01/01/2027','lus récemment','sans date de lecture ou sans renvoi'),
 ('marketplace : renvoi au juriste retiré','site/e-commerce-marketplace-maroc/index.html',"ne remplace pas l'avis d'un juriste",'suffit','sans date de lecture ou sans renvoi'),
 ('marketplace : étude Joutia non reliée','site/e-commerce-marketplace-maroc/index.html','lisez <a href="../etude-de-cas-joutia/">','lisez <a href="../etude-de-cas-rihla/">','sans lien vers l\'étude Joutia'),
 ('marketplace : taux écrit','site/e-commerce-marketplace-maroc/index.html','Une commission sur chaque vente','Une commission de 10 % sur chaque vente','montant ou taux écrit'),
 ('marketplace : aveu retiré','site/e-commerce-marketplace-maroc/index.html','Aucune marketplace livrée à un client à ce jour','Nos clients nous font confiance','mention « aucune marketplace livrée'),
 ('marketplace : étude Joutia sans lien','site/etude-de-cas-joutia/index.html','/#marketplace"','/"','aucun lien vers la section marketplace'),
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
from concurrent.futures import ThreadPoolExecutor   # quatre copies à la fois : chaque sabotage a son propre dossier
n=sum(ThreadPoolExecutor(4).map(lambda t: essai(*t), T)); print(n,'sabotages détectés sur',len(T)); sys.exit(0 if n==len(T) else 1)
