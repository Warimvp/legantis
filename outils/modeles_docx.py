"""Génère les trois documents Word gratuits du guide /cahier-des-charges-site-web-application/ (01/01/2027) : le modèle à remplir et deux
exemples remplis (un site, une application mobile).
    ~/.local/bin/uv run --no-project --with python-docx python outils/modeles_docx.py [dossier-du-site]
Entreprises, projets et besoins fictifs, dits tels dans le document. Aucun montant, aucune promesse de conformité : le modèle rappelle les
questions à poser, pas la réponse juridique. Les trois fichiers partagent le même plan (PLAN) ; outils/test_modeles_docx.py le vérifie."""
import datetime, io, os, re, sys, zipfile
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

SITE = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'site')
DOSSIER = 'cahier-des-charges-site-web-application'
ENCRE, TAMPON, GRIS = RGBColor(0x16, 0x17, 0x2E), RGBColor(0x3D, 0x36, 0xB2), RGBColor(0x5A, 0x5B, 0x70)
SAISIE, TETE, LARGEUR = 'F1F0FB', '3D36B2', 17.0
P1, P2, P3 = 'Indispensable', 'Utile', 'Plus tard'

# Plan commun. ('fiche', libellés) : deux colonnes, libellé et réponse ; ('liste', colonnes, largeurs en cm, lignes vides du modèle).
PLAN = [
    ('projet', 'Le projet en bref', 'Un prestataire doit comprendre votre demande en lisant ces cinq lignes.',
     ('fiche', [('Entreprise', 'Nom et activité, en une phrase'), ('Personne à contacter', 'Nom, fonction, téléphone ou e-mail'),
                ('Projet', 'Site vitrine, boutique en ligne, application web, application mobile'), ('Date du document', 'Jour, mois, année et numéro de version'),
                ('Réponses attendues le', 'Date limite pour recevoir les devis')])),
    ('objectif', 'Pourquoi ce projet', 'Décrivez le problème, pas encore la solution.',
     ('fiche', [('La situation aujourd\'hui', 'Comment faites-vous sans cet outil ? Qu\'est-ce qui prend du temps ou se perd ?'),
                ('Ce qui doit changer', 'Une ou deux phrases'), ('Comment vous saurez que c\'est réussi', 'Un fait que vous pourrez compter : demandes reçues, temps gagné, erreurs évitées')])),
    ('publics', 'Qui va s\'en servir', 'Une ligne par type d\'utilisateur, y compris votre équipe.',
     ('liste', ['Utilisateur', 'Ce qu\'il vient faire', 'Appareil et langue'], [4.2, 8.0, 4.8], 4)),
    ('existant', 'Ce que vous avez déjà', 'Répondez « rien » quand c\'est le cas : la réponse compte aussi dans le devis.',
     ('fiche', [('Site ou application en place', 'Adresse, et ce qu\'il faut en garder'), ('Nom de domaine', 'Lequel, et au nom de qui il est enregistré'),
                ('Logo, textes, photos', 'Prêts, à refaire ou à créer, et par qui'), ('Logiciels à relier', 'Stock, facturation, caisse, agenda, fichier Excel'),
                ('Comptes déjà ouverts', 'Hébergeur, Google, App Store, Google Play')])),
    ('pages', 'Les pages ou les écrans', 'Une page pour un site, un écran pour une application.',
     ('liste', ['Page ou écran', 'Ce qu\'on y trouve', 'Priorité'], [4.6, 9.2, 3.2], 7)),
    ('fonctions', 'Les fonctions', 'Écrivez qui fait quoi, puis la règle à respecter. Priorité : indispensable, utile ou plus tard.',
     ('liste', ['Qui fait quoi', 'Règle à respecter', 'Priorité'], [6.9, 6.9, 3.2], 8)),
    ('presentation', 'Langues et présentation', 'L\'arabe se lit de droite à gauche : c\'est une mise en page à prévoir, pas seulement une traduction.',
     ('fiche', [('Langues', 'Français, arabe, anglais, et qui traduit'), ('Style', 'Couleurs et logo, deux ou trois sites que vous aimez et pourquoi'),
                ('Accès pour tous', 'Taille des textes, contrastes, utilisation au clavier')])),
    ('technique', 'Les contraintes techniques', 'Laissez vide ce que vous ne savez pas : c\'est au prestataire de proposer.',
     ('fiche', [('Pour un site : être trouvé sur Google', 'Les recherches visées, les adresses de pages à conserver'),
                ('Pour un site : mises à jour', 'Qui modifiera les textes et les photos, et à quel rythme'),
                ('Pour une application : téléphones', 'iPhone, Android, tablette'),
                ('Pour une application : sans réseau', 'Ce qui doit marcher sans connexion'),
                ('Pour une application : notifications', 'Lesquelles, et à quel moment'),
                ('Nombre d\'utilisateurs prévu', 'Au départ, puis dans un an')])),
    ('donnees', 'Les données personnelles', 'Listez chaque information demandée à une personne. Si une ligne n\'a pas d\'utilité claire, supprimez-la.',
     ('liste', ['Donnée', 'À quoi elle sert', 'Qui la voit', 'Gardée combien de temps'], [3.8, 5.4, 4.0, 3.8], 5)),
    ('hors', 'Ce qui n\'est pas demandé', 'Cette liste évite bien des malentendus sur le prix.',
     ('liste', ['Hors du projet', 'Pourquoi, ou à quel moment'], [7.6, 9.4], 4)),
    ('livraison', 'La livraison et la suite', 'À reprendre ensuite dans le contrat.',
     ('fiche', [('Date souhaitée', 'Et la raison : ouverture, saison, salon'), ('Vérification avant mise en ligne', 'Qui teste, pendant combien de temps, sur quels appareils'),
                ('Ce qui vous est remis', 'Code source, accès, documentation, maquettes'), ('Droits sur le code et les visuels', 'Cession écrite à votre entreprise, ou licence'),
                ('Comptes', 'Nom de domaine, hébergement et magasins d\'applications ouverts au nom de votre entreprise'),
                ('Après la mise en ligne', 'Corrections, mises à jour, sauvegardes, délai de réponse')])),
    ('reponse', 'Ce que le devis doit contenir', 'Envoyez la même liste à chaque prestataire : les réponses deviennent comparables.',
     ('liste', ['Point demandé', 'Réponse du prestataire'], [8.2, 8.8], 0)),
]
REPONSE = ['Le prix, fonction par fonction, hors taxes et toutes taxes comprises', 'Ce qui n\'est pas compris dans ce prix', 'Le délai, et ce que vous devez fournir pour le tenir',
           'Les frais qui reviennent chaque mois ou chaque année', 'Qui réalise le travail, et qui répond après la mise en ligne', 'Ce qui vous est remis à la fin : code source, accès, droits',
           'Un projet comparable que vous pouvez ouvrir et essayer']

EXEMPLE_SITE = dict(
    titre='Cahier des charges', sous='Exemple rempli : le site d\'une menuiserie', fictif='Entreprise, personnes et besoins inventés pour l\'exemple.',
    projet=['Menuiserie Exemple (entreprise fictive) : portes, cuisines et placards sur mesure, 8 salariés, à Casablanca', 'Le gérant, par téléphone le matin', 'Site vitrine avec demande de devis', '4 janvier 2027, version 1', '25 janvier 2027'],
    objectif=['Les clients envoient des photos par messagerie, sans dimensions ni adresse. Il faut les rappeler deux ou trois fois avant de pouvoir chiffrer.',
              'Recevoir des demandes complètes, et montrer les réalisations sans passer par les réseaux sociaux.', 'Le nombre de demandes reçues chaque mois avec dimensions et photo, noté dans un tableau.'],
    publics=[['Particulier', 'Voir des réalisations, demander un devis', 'Téléphone ; français ou arabe'], ['Architecte', 'Vérifier le savoir-faire, trouver un contact', 'Ordinateur ; français'],
             ['Secrétaire', 'Lire les demandes, ajouter une réalisation', 'Ordinateur ; français']],
    existant=['Aucun site. Une page sur un réseau social, à garder.', 'Aucun. À enregistrer au nom de l\'entreprise.', 'Logo prêt. Environ 60 photos à trier. Textes à écrire avec le prestataire.', 'Aucun au départ.', 'Aucun.'],
    pages=[['Accueil', 'Métier, zone desservie, quatre réalisations, bouton de devis', P1], ['Cuisines', 'Étapes, matériaux, photos', P1], ['Portes et placards', 'Étapes, matériaux, photos', P1],
           ['Réalisations', 'Photos classées par type, avec la ville', P1], ['Demande de devis', 'Formulaire', P1], ['Contact', 'Téléphone, plan, horaires', P1], ['Conseils', 'Entretien du bois, choix des matériaux', P3]],
    fonctions=[['Un visiteur envoie une demande de devis', 'Type de travaux, dimensions et ville obligatoires ; jusqu\'à cinq photos', P1], ['Un visiteur reçoit une confirmation', 'E-mail envoyé dès que la demande est enregistrée', P1],
               ['La secrétaire retrouve les demandes', 'Liste triée par date, avec un statut : reçue, chiffrée, acceptée, refusée', P1], ['La secrétaire ajoute une réalisation', 'Une photo au moins, un type et une ville ; sans aide technique', P2],
               ['Un visiteur appelle depuis son téléphone', 'Un appui sur le numéro lance l\'appel', P1], ['Un visiteur change de langue', 'Il reste sur la même page', P2]],
    presentation=['Français au lancement, arabe ensuite. Traduction fournie par l\'entreprise.', 'Couleurs du logo. Beaucoup de place pour les photos, peu de texte.', 'Textes lisibles sans zoom sur un téléphone.'],
    technique=['« cuisine sur mesure Casablanca », « menuisier placard ». Aucune ancienne adresse à conserver.', 'La secrétaire, une fois par mois.', 'Sans objet.', 'Sans objet.', 'Sans objet.', 'Une secrétaire et le gérant.'],
    donnees=[['Nom, téléphone, e-mail', 'Confirmer la demande et rappeler', 'Gérant, secrétaire', 'À fixer avant la mise en ligne'], ['Ville du chantier', 'Savoir si elle est desservie', 'Gérant, secrétaire', 'Comme ci-dessus'], ['Photos du lieu', 'Préparer le chiffrage', 'Gérant, secrétaire', 'Supprimées si le devis est refusé']],
    hors=[['Vente en ligne', 'Tout est fait sur mesure'], ['Prise de rendez-vous en ligne', 'À revoir après six mois'], ['Application mobile', 'Pas de besoin identifié']],
    livraison=['Avant le printemps, période des rénovations.', 'Le gérant et la secrétaire, pendant une semaine, sur un iPhone, un Android et un ordinateur.', 'Code source, accès, une page d\'explications pour ajouter une réalisation.',
               'Cession écrite à l\'entreprise, visuels compris.', 'Tous ouverts au nom de l\'entreprise, avec son adresse e-mail.', 'Corrections et sauvegardes. Réponse sous deux jours ouvrés.'])

EXEMPLE_APP = dict(
    titre='Cahier des charges', sous='Exemple rempli : l\'application mobile d\'une salle de sport', fictif='Entreprise, personnes et besoins inventés pour l\'exemple.',
    projet=['Salle Exemple (entreprise fictive) : cours collectifs et musculation, deux salles à Rabat', 'La responsable des plannings, par e-mail', 'Application mobile pour les adhérents, avec une gestion sur ordinateur', '4 janvier 2027, version 1', '1er février 2027'],
    objectif=['Les places se réservent par téléphone et par message. Des cours affichent complet alors que des places se libèrent sans que personne ne le sache.',
              'L\'adhérent réserve et annule seul. Une place libérée est proposée au suivant.', 'Le nombre d\'appels pour réserver, et le nombre de places vides dans les cours complets.'],
    publics=[['Adhérent', 'Réserver, annuler, voir ses prochains cours', 'iPhone ou Android ; français ou arabe'], ['Coach', 'Voir la liste des présents', 'Téléphone ; français'], ['Responsable', 'Créer les cours, suivre le remplissage', 'Ordinateur ; français']],
    existant=['Un site vitrine, à garder tel quel.', 'Enregistré au nom de la gérante : à transférer à la société.', 'Logo et photos prêts.', 'Liste des adhérents dans un fichier Excel, à reprendre.', 'Aucun compte App Store ni Google Play.'],
    pages=[['Connexion', 'Numéro de téléphone et code reçu', P1], ['Planning', 'Cours de la semaine, par salle, places restantes', P1], ['Fiche d\'un cours', 'Horaire, coach, niveau, bouton pour réserver', P1], ['Mes cours', 'Réservations à venir, annulation', P1],
           ['Liste de présence', 'Écran du coach : présents et absents', P2], ['Gestion des cours', 'Sur ordinateur : créer, modifier, annuler', P1], ['Mon profil', 'Langue, notifications, suppression du compte', P1]],
    fonctions=[['Un adhérent réserve une place', 'Abonnement en cours ; un seul cours à la même heure', P1], ['Un adhérent annule', 'Jusqu\'à deux heures avant le cours', P1], ['Un adhérent rejoint la liste d\'attente', 'La place libérée va au premier inscrit, qui a 30 minutes pour confirmer', P1],
               ['L\'application envoie un rappel', 'La veille à 18 h, sauf si l\'adhérent l\'a coupé', P2], ['Le coach note les présents', 'Possible sans réseau, envoyé au retour de la connexion', P2], ['La responsable annule un cours', 'Tous les inscrits sont prévenus', P1], ['Un adhérent paie son abonnement', 'À étudier avec la banque', P3]],
    presentation=['Français et arabe au lancement. Traduction relue par une personne de l\'équipe.', 'Simple, sombre, lisible en salle.', 'Boutons faciles à toucher, contrastes élevés.'],
    technique=['Sans objet : le site actuel reste en place.', 'Sans objet.', 'iPhone et Android, pas de tablette.', 'Consulter ses réservations, noter les présents.', 'Rappel de la veille, place libérée, cours annulé.', '400 adhérents au départ, 800 dans un an.'],
    donnees=[['Nom et téléphone', 'Ouvrir le compte et prévenir', 'Responsable, coach', 'À fixer avant la mise en ligne'], ['Cours réservés', 'Gérer les places', 'Responsable, coach', 'À fixer avant la mise en ligne'], ['Certificat médical', 'Aucune utilité : ne pas le demander dans l\'application', 'Personne', 'Jamais enregistré']],
    hors=[['Paiement dans l\'application', 'Deuxième étape, après l\'accord de la banque'], ['Suivi des performances', 'Pas demandé par les adhérents'], ['Refonte du site', 'Projet séparé']],
    livraison=['Avant la rentrée de septembre.', 'Dix adhérents volontaires et deux coachs, pendant deux semaines, sur leurs propres téléphones.', 'Code source, accès, documentation, clés de signature de l\'application.',
               'Cession écrite à la société.', 'Comptes App Store et Google Play ouverts au nom de la société.', 'Corrections, adaptation aux nouvelles versions d\'iPhone et d\'Android, sauvegardes.'])


def typo(t):
    """Espaces insécables du français, apostrophe droite gardée (comme le site)."""
    return re.sub(r' (?=[:;?!»])', '\u00a0', t).replace('« ', '«\u00a0').replace('e-mail', 'e\u2011mail')


def ombre(cellule, couleur):
    pr = cellule._tc.get_or_add_tcPr(); o = OxmlElement('w:shd')
    for k, v in (('val', 'clear'), ('color', 'auto'), ('fill', couleur)): o.set(qn('w:' + k), v)
    pr.append(o)


def ecrire(par, texte, taille=10.5, couleur=ENCRE, gras=False, ital=False):
    r = par.add_run(typo(texte)); r.font.size, r.font.color.rgb, r.bold, r.italic = Pt(taille), couleur, gras, ital
    return r


def remplir(cellule, texte, **k):
    p = cellule.paragraphs[0]; p.paragraph_format.space_before = p.paragraph_format.space_after = Pt(3); ecrire(p, texte, **k)


def tableau(doc, largeurs):
    t = doc.add_table(rows=0, cols=len(largeurs)); t.style, t.autofit, t.alignment = 'Table Grid', False, WD_TABLE_ALIGNMENT.CENTER
    for c, l in zip(t.columns, largeurs): c.width = Cm(l)
    b = OxmlElement('w:tblBorders')
    for cote in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'):
        e = OxmlElement('w:' + cote)
        for k, v in (('val', 'single'), ('sz', '4'), ('space', '0'), ('color', 'C9CAD6')): e.set(qn('w:' + k), v)
        b.append(e)
    pr = t._tbl.tblPr; suivant = next((e for e in pr if e.tag in (qn('w:shd'), qn('w:tblLayout'), qn('w:tblCellMar'), qn('w:tblLook'))), None)
    suivant.addprevious(b) if suivant is not None else pr.append(b)
    return t


def ligne(t, largeurs, hauteur=None, tete=False):
    r = t.add_row(); pr = r._tr.get_or_add_trPr(); pr.append(OxmlElement('w:cantSplit'))
    if hauteur: r.height = Cm(hauteur)
    if tete: pr.append(OxmlElement('w:tblHeader'))
    for c, l in zip(r.cells, largeurs): c.width = Cm(l)
    return r.cells


def champ(par, code):
    for genre, texte in (('begin', None), (None, code), ('end', None)):
        r = par.add_run(); r.font.size, r.font.color.rgb = Pt(8.5), GRIS
        if genre: e = OxmlElement('w:fldChar'); e.set(qn('w:fldCharType'), genre)
        else: e = OxmlElement('w:instrText'); e.set(qn('xml:space'), 'preserve'); e.text = texte
        r._r.append(e)


def document(exemple=None):
    doc = Document(); s = doc.sections[0]
    s.page_width, s.page_height = Cm(21), Cm(29.7); s.left_margin = s.right_margin = Cm(2); s.top_margin = s.bottom_margin = Cm(1.9)
    for nom, taille, avant, apres, coul in (('Normal', 10.5, 0, 4, ENCRE), ('Title', 26, 0, 2, ENCRE), ('Heading 1', 14, 16, 3, TAMPON)):
        st = doc.styles[nom]; st.font.name, st.font.size, st.font.color.rgb = 'Arial', Pt(taille), coul
        st.font.bold = nom != 'Normal'; st.paragraph_format.space_before, st.paragraph_format.space_after = Pt(avant), Pt(apres); st.paragraph_format.keep_with_next = nom != 'Normal'
        f = st.element.get_or_add_rPr().get_or_add_rFonts()
        for a in list(f.attrib):
            if 'heme' in a: del f.attrib[a]
        for a in ('ascii', 'hAnsi', 'cs', 'eastAsia'): f.set(qn('w:' + a), 'Arial')
    filet = doc.styles['Title'].element.pPr.find(qn('w:pBdr'))
    if filet is not None: doc.styles['Title'].element.pPr.remove(filet)
    langue = OxmlElement('w:lang'); langue.set(qn('w:val'), 'fr-FR'); doc.styles['Normal'].element.get_or_add_rPr().append(langue)
    doc.add_paragraph(typo(exemple['titre'] if exemple else 'Cahier des charges'), style='Title')
    ecrire(doc.add_paragraph(), exemple['sous'] if exemple else 'Site web ou application : modèle à remplir', taille=13, couleur=GRIS)
    ecrire(doc.add_paragraph(), exemple['fictif'] if exemple else 'Remplissez les cases teintées, effacez les indications en italique et supprimez ce qui ne vous concerne pas. Une réponse courte vaut mieux qu\'une case devinée.', ital=True, couleur=GRIS)
    for n, (cle, titre, aide, forme) in enumerate(PLAN, 1):
        doc.add_paragraph(typo(f'{n}. {titre}'), style='Heading 1')
        p = doc.add_paragraph(); p.paragraph_format.keep_with_next = True; ecrire(p, aide, taille=9.5, couleur=GRIS)
        if forme[0] == 'fiche':
            larg = [5.4, LARGEUR - 5.4]; t = tableau(doc, larg)
            reponses = exemple[cle] if exemple else [None] * len(forme[1]); assert len(reponses) == len(forme[1]), cle
            for (lib, indice), rep in zip(forme[1], reponses):
                a, b = ligne(t, larg, None if exemple else 1.0); remplir(a, lib, gras=True, taille=10); ombre(b, SAISIE)
                remplir(b, rep) if rep else remplir(b, indice, taille=9.5, couleur=GRIS, ital=True)
        else:
            _, cols, larg, vides = forme; t = tableau(doc, larg)
            for c, lib in zip(ligne(t, larg, tete=True), cols): ombre(c, TETE); remplir(c, lib, gras=True, taille=10, couleur=RGBColor(255, 255, 255))
            lignes = [[q, ''] for q in REPONSE] if cle == 'reponse' else exemple[cle] if exemple else [[''] * len(cols)] * vides
            for vals in lignes:
                assert len(vals) == len(cols), cle
                for i, (c, v) in enumerate(zip(ligne(t, larg, None if exemple and cle != 'reponse' else 0.85), vals)):
                    if cle != 'reponse' or i: ombre(c, SAISIE)
                    remplir(c, v, taille=10)
        for r in t.rows[:-1]:   # un tableau court ne se coupe pas entre deux pages
            if len(t.rows) <= 9:
                for c in r.cells: c.paragraphs[0].paragraph_format.keep_with_next = True
    doc.settings.element.find(qn('w:zoom')).set(qn('w:percent'), '100')   # attribut exigé par le format, absent du gabarit de python-docx
    pied = s.footer.paragraphs[0]; pied.alignment = WD_ALIGN_PARAGRAPH.CENTER
    ecrire(pied, f'Modèle gratuit, à adapter à votre projet · legantis.net/{DOSSIER}/ · page ', taille=8.5, couleur=GRIS); champ(pied, 'PAGE')
    c = doc.core_properties; c.author = c.last_modified_by = 'Legantis'; c.language = 'fr-FR'; c.comments = ''
    c.title = typo('Cahier des charges, ' + (exemple['sous'][0].lower() + exemple['sous'][1:] if exemple else 'modèle pour un site web ou une application')); c.created = c.modified = datetime.datetime(2027, 1, 1)
    return doc


def enregistrer(doc, chemin):
    """Archive reproductible : mêmes octets à chaque génération (dates fixes, aucune entrée de dossier)."""
    brut = io.BytesIO(); doc.save(brut)
    with zipfile.ZipFile(brut) as src, zipfile.ZipFile(chemin, 'w', zipfile.ZIP_DEFLATED) as dst:
        for i in src.infolist():
            if i.is_dir(): continue
            z = zipfile.ZipInfo(i.filename, (2027, 1, 1, 0, 0, 0)); z.compress_type = zipfile.ZIP_DEFLATED; dst.writestr(z, src.read(i.filename))


FICHIERS = {'modele-cahier-des-charges.docx': None, 'exemple-cahier-des-charges-site-web.docx': EXEMPLE_SITE, 'exemple-cahier-des-charges-application-mobile.docx': EXEMPLE_APP}
if __name__ == '__main__':
    os.makedirs(os.path.join(SITE, DOSSIER), exist_ok=True)
    for nom, ex in FICHIERS.items():
        ch = os.path.join(SITE, DOSSIER, nom); enregistrer(document(ex), ch); print(nom, os.path.getsize(ch), 'octets')
