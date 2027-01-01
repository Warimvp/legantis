"""Génère les quatre modèles Excel gratuits liés aux guides de /logiciels/<fiche>/<guide>/ (13/12/2026).
    ~/.local/bin/uv run --no-project --with openpyxl python outils/modeles_xlsx.py [dossier-du-site]
Aucune donnée personnelle : lots, logements, locataires et salariés sont des exemples nommés « exemple » / « Salarié 1 ».
Aucune règle légale n'est codée en dur : la quote-part vient du règlement de copropriété, le nombre de jours de congé acquis par
mois est saisi par l'utilisateur (cellule vide au départ), les jours fériés aussi. Formules vérifiées par outils/test_modeles_xlsx.py
(recalcul par LibreOffice, puis relecture des valeurs)."""
import datetime, os, sys
from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.formatting.rule import FormulaRule

SITE = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'site')
ENCRE, TAMPON, CHAUX, SAISIE = '16172E', '3D36B2', 'F6F7F9', 'ECEBFA'
TITRE = Font(name='Arial', size=14, bold=True, color=ENCRE)
ENTETE = Font(name='Arial', size=10, bold=True, color='FFFFFF')
NORMAL = Font(name='Arial', size=10, color=ENCRE)
NOTE = Font(name='Arial', size=9, italic=True, color='4A4B63')
FOND_ENTETE = PatternFill('solid', fgColor=TAMPON)
FOND_SAISIE = PatternFill('solid', fgColor=SAISIE)
FOND_CALCUL = PatternFill('solid', fgColor=CHAUX)
TRAIT = Side(style='thin', color='C9CAD6')
CADRE = Border(left=TRAIT, right=TRAIT, top=TRAIT, bottom=TRAIT)
MAD = '#,##0.00 "MAD"'
DATE = 'DD/MM/YYYY'
ROUGE = PatternFill('solid', fgColor='F8D7DA')


def entete(ws, ligne, titres, largeurs):
    for i, (t, l) in enumerate(zip(titres, largeurs), start=1):
        c = ws.cell(row=ligne, column=i, value=t)
        c.font, c.fill, c.alignment, c.border = ENTETE, FOND_ENTETE, Alignment(wrap_text=True, vertical='center'), CADRE
        ws.column_dimensions[c.column_letter].width = l
    ws.row_dimensions[ligne].height = 30
    ws.freeze_panes = ws.cell(row=ligne + 1, column=1)


def case(ws, ref, valeur=None, saisie=False, fmt=None, gras=False):
    c = ws[ref]
    if valeur is not None: c.value = valeur
    c.font = Font(name='Arial', size=10, color=ENCRE, bold=gras)
    c.fill = FOND_SAISIE if saisie else FOND_CALCUL
    c.border = CADRE
    if fmt: c.number_format = fmt
    return c


def mode_emploi(wb, titre, lignes, source):
    ws = wb.active; ws.title = "Mode d'emploi"
    ws.column_dimensions['A'].width = 110
    ws['A1'] = titre; ws['A1'].font = TITRE
    r = 3
    for l in lignes:
        ws.cell(row=r, column=1, value=l).font = NORMAL
        ws.cell(row=r, column=1).alignment = Alignment(wrap_text=True, vertical='top'); r += 1
    r += 1
    ws.cell(row=r, column=1, value='Cases bleu pâle : à remplir. Cases grises : calculées, ne pas écraser.').font = NOTE; r += 1
    for l in source:
        ws.cell(row=r, column=1, value=l).font = NOTE
        ws.cell(row=r, column=1).alignment = Alignment(wrap_text=True, vertical='top'); r += 1
    ws.cell(row=r + 1, column=1, value='Modèle gratuit publié par Legantis (legantis.net), sans inscription. Il ne remplace pas votre règlement, votre contrat ni le conseil d\'un professionnel : vérifiez chaque résultat.').font = NOTE
    ws.cell(row=r + 1, column=1).alignment = Alignment(wrap_text=True)
    return ws


# ── Syndic : répartition des charges par quote-part ────────────────────────────────────────────────────────────────────────────
def syndic(chemin):
    wb = Workbook()
    mode_emploi(wb, 'Répartition des charges de copropriété par quote-part', [
        '1. Feuille « Paramètres » : nom de la copropriété, exercice, budget prévisionnel voté par l\'assemblée générale, provision ou réserve votée, nombre d\'appels de fonds dans l\'exercice et total des quotes-parts écrit dans votre règlement de copropriété (souvent 1 000 ou 10 000).',
        '2. Feuille « Lots » : un lot par ligne, avec sa quote-part telle qu\'elle figure au règlement de copropriété. Le contrôle de la feuille « Paramètres » doit afficher OK : la somme des quotes-parts saisies doit égaler le total déclaré.',
        '3. La part annuelle de chaque lot = (budget + provision) × quote-part du lot ÷ total des quotes-parts, arrondie au centime ; l\'appel par période = part annuelle ÷ nombre d\'appels. L\'écart d\'arrondi éventuel est affiché, à régler comme le prévoit votre assemblée.',
        '4. Feuille « Encaissements » : indiquez combien d\'appels ont déjà été émis, puis les sommes reçues de chaque lot. Le solde et le statut (à jour, à relancer, avance) se calculent seuls.',
        'Les valeurs déjà saisies sont un exemple fictif (8 lots, total 1 000) : remplacez-les par les vôtres.',
        'Charges liées à un équipement ou à un service utilisé par une partie des lots seulement (ascenseur d\'une cage, par exemple) : faites un second tableau limité aux lots concernés, avec la clé prévue par votre règlement.',
    ], ['Sources (consultées le 13/12/2026) : loi n° 18-00 relative au statut de la copropriété des immeubles bâtis, modifiée par la loi n° 106-12, articles 6, 9, 24, 26, 36 et 37 (texte publié par l\'ANCFCC) ; version consolidée du ministère de la Justice (adala.justice.gov.ma) du 22/08/2024, après la loi n° 39-24, qui ne modifie pas ces articles.',
        'Guide : https://legantis.net/logiciels/syndic/repartition-charges-copropriete/'])
    p = wb.create_sheet('Paramètres')
    p.column_dimensions['A'].width = 46; p.column_dimensions['B'].width = 26; p.column_dimensions['C'].width = 60
    p['A1'] = 'Paramètres de l\'exercice'; p['A1'].font = TITRE
    lignes = [('Copropriété', 'Résidence exemple', None, 'Nom de la copropriété'),
              ('Exercice', 2027, '0', 'Année de l\'exercice'),
              ('Budget prévisionnel voté', 120000, MAD, 'Montant voté par l\'assemblée générale (art. 24 de la loi 18-00)'),
              ('Provision ou réserve votée', 0, MAD, 'Grands travaux, compte de réserve (art. 24 et 37 bis), 0 si aucune'),
              ('Nombre d\'appels dans l\'exercice', 4, '0', 'Par défaut, un appel le premier jour de chaque trimestre (art. 24), sauf autre période fixée par l\'assemblée'),
              ('Total des quotes-parts au règlement', 1000, '#,##0', 'Total écrit dans votre règlement de copropriété')]
    for i, (lib, val, fmt, aide) in enumerate(lignes, start=3):
        p.cell(row=i, column=1, value=lib).font = NORMAL
        case(p, f'B{i}', val, saisie=True, fmt=fmt)
        p.cell(row=i, column=3, value=aide).font = NOTE
    for i, (lib, formule, fmt) in enumerate([('Total à appeler sur l\'exercice', '=B5+B6', MAD),
                                              ('Somme des quotes-parts saisies', '=SUM(Lots!C5:C104)', '#,##0'),
                                              ('Contrôle des quotes-parts', '=IF(B8=0,"Total à saisir",IF(B11=B8,"OK","ÉCART de "&(B11-B8)&" : corrigez la feuille Lots"))', None),
                                              ('Somme des parts annuelles arrondies', '=SUM(Lots!E5:E104)', MAD),
                                              ('Écart d\'arrondi (total − somme des parts)', '=ROUND(B10-B13,2)', MAD)], start=10):
        p.cell(row=i, column=1, value=lib).font = Font(name='Arial', size=10, color=ENCRE, bold=True)
        case(p, f'B{i}', formule, fmt=fmt)
    p.conditional_formatting.add('B12', FormulaRule(formula=['B12<>"OK"'], fill=ROUGE))
    l = wb.create_sheet('Lots')
    l['A1'] = 'Lots et quotes-parts'; l['A1'].font = TITRE
    l['A2'] = 'Une ligne par lot (100 lignes prévues). La quote-part est celle du règlement de copropriété.'; l['A2'].font = NOTE
    entete(l, 4, ['Lot', 'Copropriétaire (facultatif)', 'Quote-part (tantièmes)', 'Part du total', 'Part annuelle', 'Appel par période'], [14, 30, 18, 14, 18, 18])
    exemple = [('A1', 95), ('A2', 110), ('A3', 125), ('A4', 140), ('B1', 95), ('B2', 110), ('B3', 125), ('B4', 200)]
    for r in range(5, 105):
        lot, qp = exemple[r - 5] if r - 5 < len(exemple) else (None, None)
        case(l, f'A{r}', lot, saisie=True); case(l, f'B{r}', None, saisie=True); case(l, f'C{r}', qp, saisie=True, fmt='#,##0')
        case(l, f'D{r}', f'=IF(OR(C{r}="",Paramètres!$B$8=0),"",C{r}/Paramètres!$B$8)', fmt='0.00%')
        case(l, f'E{r}', f'=IF(OR(C{r}="",Paramètres!$B$8=0),"",ROUND(Paramètres!$B$10*C{r}/Paramètres!$B$8,2))', fmt=MAD)
        case(l, f'F{r}', f'=IF(OR(E{r}="",Paramètres!$B$7=0),"",ROUND(E{r}/Paramètres!$B$7,2))', fmt=MAD)
    e = wb.create_sheet('Encaissements')
    e['A1'] = 'Encaissements et soldes'; e['A1'].font = TITRE
    e['A2'] = 'Appels déjà émis :'; e['A2'].font = NORMAL
    case(e, 'C2', 1, saisie=True, fmt='0')
    e['D2'] = 'nombre d\'appels de fonds déjà adressés aux copropriétaires sur l\'exercice'; e['D2'].font = NOTE
    entete(e, 4, ['Lot', 'Appelé à ce jour', 'Versement 1', 'Versement 2', 'Versement 3', 'Versement 4', 'Encaissé', 'Solde dû', 'Statut'], [14, 18, 14, 14, 14, 14, 16, 16, 16])
    for r in range(5, 105):
        case(e, f'A{r}', f'=IF(Lots!A{r}="","",Lots!A{r})')
        case(e, f'B{r}', f'=IF(Lots!F{r}="","",ROUND(Lots!F{r}*$C$2,2))', fmt=MAD)
        for col in 'CDEF': case(e, f'{col}{r}', None, saisie=True, fmt=MAD)
        case(e, f'G{r}', f'=IF(A{r}="","",SUM(C{r}:F{r}))', fmt=MAD)
        case(e, f'H{r}', f'=IF(A{r}="","",ROUND(B{r}-G{r},2))', fmt=MAD)
        case(e, f'I{r}', f'=IF(A{r}="","",IF(H{r}>0,"À relancer",IF(H{r}<0,"Avance","À jour")))')
    e['C5'] = 2850; e['C6'] = 3300; e['C7'] = 1000
    e.conditional_formatting.add('I5:I104', FormulaRule(formula=['I5="À relancer"'], fill=ROUGE))
    wb.properties.creator = 'Legantis'; wb.properties.lastModifiedBy = 'Legantis'   # pas de nom de personne dans les métadonnées
    wb.save(chemin)


# ── Immobilier : suivi des loyers et quittance ───────────────────────────────────────────────────────────────────────────────────
def immobilier(chemin):
    wb = Workbook()
    mode_emploi(wb, 'Suivi des loyers et quittances', [
        '1. Feuille « Biens » : un logement par ligne (référence, adresse, locataire, bailleur, loyer et charges mensuels, début du bail).',
        '2. Feuille « Paiements » : une ligne par paiement reçu, avec le mois concerné (premier jour du mois), la part du loyer et la part des charges, et le mode de paiement.',
        '3. Feuille « Suivi » : choisissez l\'année ; le reste dû de chaque mois s\'affiche par logement (en rouge s\'il reste quelque chose à payer).',
        '4. Feuille « Quittance » : choisissez le logement et le mois, imprimez, puis signez. Si le mois n\'est pas entièrement payé, le document devient un reçu de paiement partiel.',
        'Les valeurs déjà saisies sont un exemple fictif : remplacez-les par les vôtres.',
    ], ['Source (consultée le 13/12/2026) : loi n° 67-12 relative aux rapports contractuels entre bailleurs et locataires des locaux à usage d\'habitation ou à usage professionnel, article 11 (le bailleur remet au locataire un reçu signé par lui ou par son mandataire, qui détaille les sommes payées en distinguant le loyer et les charges). Version consolidée du ministère de la Justice (adala.justice.gov.ma) au 21/02/2019, publiée en arabe ; traduction de travail.',
        'Guide : https://legantis.net/logiciels/immobilier/quittance-de-loyer-maroc/'])
    b = wb.create_sheet('Biens')
    b['A1'] = 'Logements loués'; b['A1'].font = TITRE
    entete(b, 4, ['Référence', 'Adresse du logement', 'Locataire', 'Bailleur', 'Loyer mensuel', 'Charges mensuelles', 'Début du bail'], [12, 40, 26, 26, 16, 18, 14])
    ex = [('L1', 'Logement exemple 1', 'Locataire exemple 1', 'Bailleur exemple', 4000, 300, datetime.date(2026, 1, 1)),
          ('L2', 'Logement exemple 2', 'Locataire exemple 2', 'Bailleur exemple', 3200, 0, datetime.date(2026, 3, 1))]
    for r in range(5, 55):
        v = ex[r - 5] if r - 5 < len(ex) else (None,) * 7
        for col, val, fmt in zip('ABCDEFG', v, (None, None, None, None, MAD, MAD, DATE)): case(b, f'{col}{r}', val, saisie=True, fmt=fmt)
    pa = wb.create_sheet('Paiements')
    pa['A1'] = 'Paiements reçus'; pa['A1'].font = TITRE
    entete(pa, 4, ['Date du paiement', 'Référence du logement', 'Mois concerné (1er du mois)', 'Part loyer', 'Part charges', 'Mode de paiement', 'Référence (chèque, virement…)'], [16, 14, 18, 14, 14, 18, 28])
    exp = [(datetime.date(2026, 1, 3), 'L1', datetime.date(2026, 1, 1), 4000, 300, 'Virement', 'Exemple'),
           (datetime.date(2026, 2, 4), 'L1', datetime.date(2026, 2, 1), 2000, 300, 'Espèces', 'Exemple'),
           (datetime.date(2026, 3, 2), 'L2', datetime.date(2026, 3, 1), 3200, 0, 'Chèque', 'Exemple')]
    for r in range(5, 505):
        v = exp[r - 5] if r - 5 < len(exp) else (None,) * 7
        for col, val, fmt in zip('ABCDEFG', v, (DATE, None, 'MMMM YYYY', MAD, MAD, None, None)): case(pa, f'{col}{r}', val, saisie=True, fmt=fmt)
    dv = DataValidation(type='list', formula1='=Biens!$A$5:$A$54', allow_blank=True); pa.add_data_validation(dv); dv.add('B5:B504')
    dm = DataValidation(type='list', formula1='"Espèces,Virement,Chèque,Autre"', allow_blank=True); pa.add_data_validation(dm); dm.add('F5:F504')
    s = wb.create_sheet('Suivi')
    s['A1'] = 'Reste dû par mois'; s['A1'].font = TITRE
    s['A2'] = 'Année :'; s['A2'].font = NORMAL
    case(s, 'B2', 2026, saisie=True, fmt='0')
    mois = ['janv.', 'févr.', 'mars', 'avr.', 'mai', 'juin', 'juil.', 'août', 'sept.', 'oct.', 'nov.', 'déc.']
    entete(s, 4, ['Logement'] + mois + ['Total dû'], [12] + [11] * 12 + [14])
    for r in range(5, 55):
        case(s, f'A{r}', f'=IF(Biens!A{r}="","",Biens!A{r})')
        for m in range(1, 13):
            col = s.cell(row=r, column=m + 1).column_letter
            d = f'DATE($B$2,{m},1)'
            f = (f'=IF(OR($A{r}="",Biens!$G{r}="",{d}<DATE(YEAR(Biens!$G{r}),MONTH(Biens!$G{r}),1)),"",'
                 f'ROUND(Biens!$E{r}+Biens!$F{r}-SUMIFS(Paiements!$D$5:$D$504,Paiements!$B$5:$B$504,$A{r},Paiements!$C$5:$C$504,{d})'
                 f'-SUMIFS(Paiements!$E$5:$E$504,Paiements!$B$5:$B$504,$A{r},Paiements!$C$5:$C$504,{d}),2))')
            case(s, f'{col}{r}', f, fmt='#,##0.00')
        case(s, f'N{r}', f'=IF(A{r}="","",SUM(B{r}:M{r}))', fmt=MAD)
    s.conditional_formatting.add('B5:M54', FormulaRule(formula=['AND(ISNUMBER(B5),B5>0)'], fill=ROUGE))
    q = wb.create_sheet('Quittance')
    q.column_dimensions['A'].width = 30; q.column_dimensions['B'].width = 50
    q['A1'] = 'Choisissez le logement et le mois :'; q['A1'].font = NOTE
    q['A2'] = 'Logement'; case(q, 'B2', 'L1', saisie=True)
    q['A3'] = 'Mois (1er du mois)'; case(q, 'B3', datetime.date(2026, 1, 1), saisie=True, fmt='MMMM YYYY')
    dq = DataValidation(type='list', formula1='=Biens!$A$5:$A$54', allow_blank=False); q.add_data_validation(dq); dq.add('B2')
    lig = f'MATCH($B$2,Biens!$A$5:$A$54,0)'
    calc = [('Bailleur', f'=IFERROR(INDEX(Biens!$D$5:$D$54,{lig}),"")', None),
            ('Locataire', f'=IFERROR(INDEX(Biens!$C$5:$C$54,{lig}),"")', None),
            ('Adresse du logement', f'=IFERROR(INDEX(Biens!$B$5:$B$54,{lig}),"")', None),
            ('Loyer dû', f'=IFERROR(INDEX(Biens!$E$5:$E$54,{lig}),0)', MAD),
            ('Charges dues', f'=IFERROR(INDEX(Biens!$F$5:$F$54,{lig}),0)', MAD),
            ('Loyer payé', '=SUMIFS(Paiements!$D$5:$D$504,Paiements!$B$5:$B$504,$B$2,Paiements!$C$5:$C$504,$B$3)', MAD),
            ('Charges payées', '=SUMIFS(Paiements!$E$5:$E$504,Paiements!$B$5:$B$504,$B$2,Paiements!$C$5:$C$504,$B$3)', MAD),
            ('Total payé', '=B11+B12', MAD),
            ('Dernier paiement le', '=IFERROR(IF(B13=0,"",_xlfn.MAXIFS(Paiements!$A$5:$A$504,Paiements!$B$5:$B$504,$B$2,Paiements!$C$5:$C$504,$B$3)),"")', DATE)]
    for i, (lib, f, fmt) in enumerate(calc, start=6):
        q.cell(row=i, column=1, value=lib).font = NORMAL
        case(q, f'B{i}', f, fmt=fmt)
    q['A16'] = '=IF(B13=0,"AUCUN PAIEMENT ENREGISTRÉ",IF(AND(B11>=B9,B12>=B10),"QUITTANCE DE LOYER","REÇU DE PAIEMENT PARTIEL"))'
    q['A16'].font = Font(name='Arial', size=16, bold=True, color=TAMPON)
    q['A18'] = ('="Je soussigné(e) "&B6&", bailleur du logement situé "&B8&", reconnais avoir reçu de "&B7&" la somme de "'
                '&FIXED(B13,2)&" MAD au titre du mois de "&TEXT(MONTH(B3),"00")&"/"&YEAR(B3)&", soit "&FIXED(B11,2)&" MAD de loyer et "'
                '&FIXED(B12,2)&" MAD de charges."')
    q['A18'].alignment = Alignment(wrap_text=True, vertical='top'); q.merge_cells('A18:B21'); q['A18'].font = NORMAL
    q['A23'] = '=IF(AND(B13>0,OR(B11<B9,B12<B10)),"Reste à payer pour ce mois : "&FIXED(B9+B10-B13,2)&" MAD.","")'; q['A23'].font = NORMAL
    q['A25'] = 'Fait à ____________________, le ____ / ____ / ________'; q['A25'].font = NORMAL
    q['A27'] = 'Signature du bailleur ou de son mandataire :'; q['A27'].font = NORMAL
    q['A31'] = 'Reçu remis en application de l\'article 11 de la loi n° 67-12 : signé par le bailleur ou par son mandataire, il distingue le loyer et les charges.'
    q['A31'].font = NOTE; q.merge_cells('A31:B32'); q['A31'].alignment = Alignment(wrap_text=True)
    q.print_area = 'A16:B32'
    q.page_setup.orientation = 'portrait'; q.page_setup.fitToWidth = 1
    wb.move_sheet('Quittance', offset=-3)
    wb.properties.creator = 'Legantis'; wb.properties.lastModifiedBy = 'Legantis'   # pas de nom de personne dans les métadonnées
    wb.save(chemin)


# ── RH : suivi des congés ──────────────────────────────────────────────────────────────────────────────────────────────────────────
def rh(chemin):
    wb = Workbook()
    mode_emploi(wb, 'Suivi des congés annuels payés', [
        '1. Feuille « Paramètres » : période de référence, date de calcul, jours de repos hebdomadaire et jours fériés chômés de l\'année dans votre entreprise.',
        '2. Saisissez aussi le nombre de jours de congé acquis par mois de service qui s\'applique à vos salariés. La case est vide au départ : le Code du travail fixe un minimum (article 231), votre contrat, votre convention collective, votre règlement intérieur ou l\'usage peuvent prévoir mieux. Pour un salarié de moins de 18 ans, utilisez la colonne « Jours en plus ».',
        '3. Feuille « Salariés » : un salarié par ligne (prénom ou matricule suffit), date d\'entrée, solde reporté. Les mois de service de la période sont calculés en mois complets jusqu\'à la date de calcul : corrigez-les si une absence ne compte pas comme travail effectif (articles 237 à 239).',
        '4. Feuille « Congés » : une ligne par demande. Les jours décomptés excluent les jours de repos hebdomadaire et les jours fériés saisis. Seuls les congés annuels « Validé » réduisent le solde ; les demandes « Demandé » s\'affichent à part.',
        'Les valeurs déjà saisies sont un exemple fictif : remplacez-les par les vôtres. Ce fichier ne calcule ni salaire ni indemnité.',
    ], ['Sources (consultées le 13/12/2026) : loi n° 65-99 relative au Code du travail, articles 231 à 246 (congé annuel payé), version consolidée publiée par le ministère de la Justice (adala.justice.gov.ma), à jour au 26/10/2011.',
        'Guide : https://legantis.net/logiciels/rh/gestion-des-conges-maroc/'])
    p = wb.create_sheet('Paramètres')
    p.column_dimensions['A'].width = 44; p.column_dimensions['B'].width = 22; p.column_dimensions['C'].width = 4; p.column_dimensions['D'].width = 24; p.column_dimensions['E'].width = 30
    p['A1'] = 'Paramètres'; p['A1'].font = TITRE
    lignes = [('Entreprise', 'Entreprise exemple', None),
              ('Début de la période de référence', datetime.date(2026, 1, 1), DATE),
              ('Fin de la période de référence', datetime.date(2026, 12, 31), DATE),
              ('Date de calcul des droits', datetime.date(2026, 7, 1), DATE),
              ('Jours acquis par mois de service (à saisir)', None, '0.0'),
              ('Repos hebdomadaire', 'Dimanche', None)]
    for i, (lib, val, fmt) in enumerate(lignes, start=3):
        p.cell(row=i, column=1, value=lib).font = NORMAL
        case(p, f'B{i}', val, saisie=True, fmt=fmt)
    p['A10'] = 'Code utilisé par les formules (ne pas modifier)'; p['A10'].font = NOTE
    case(p, 'B10', '=IF(B8="Samedi et dimanche",1,IF(B8="Vendredi",16,11))')
    dr = DataValidation(type='list', formula1='"Dimanche,Samedi et dimanche,Vendredi"', allow_blank=False); p.add_data_validation(dr); dr.add('B8')
    p['A12'] = '=IF(B7="","À FAIRE : saisissez le nombre de jours acquis par mois de service (case B7).","")'
    p['A12'].font = Font(name='Arial', size=10, bold=True, color='A4161A')
    p['D2'] = 'Jours fériés chômés'; p['D2'].font = Font(name='Arial', size=10, bold=True, color=ENCRE)
    p['E2'] = 'Saisissez les dates de l\'année (liste officielle publiée chaque année)'; p['E2'].font = NOTE
    for r in range(3, 33): case(p, f'D{r}', None, saisie=True, fmt=DATE)
    s = wb.create_sheet('Salariés')
    s['A1'] = 'Droits et soldes par salarié'; s['A1'].font = TITRE
    entete(s, 4, ['Salarié', 'Date d\'entrée', 'Solde reporté (jours)', 'Mois de service sur la période', 'Jours en plus (ancienneté, âge, contrat)', 'Jours acquis', 'Congés pris (validés)', 'Demandes en attente', 'Solde disponible'], [18, 14, 14, 16, 20, 14, 14, 14, 14])
    ex = [('Salarié 1', datetime.date(2025, 3, 1), 4, 0), ('Salarié 2', datetime.date(2026, 4, 15), 0, 0)]
    for r in range(5, 105):
        v = ex[r - 5] if r - 5 < len(ex) else (None,) * 4
        case(s, f'A{r}', v[0], saisie=True); case(s, f'B{r}', v[1], saisie=True, fmt=DATE); case(s, f'C{r}', v[2], saisie=True, fmt='0.0')
        debut = f'MAX(B{r},Paramètres!$B$4)'; fin = 'MIN(Paramètres!$B$6,Paramètres!$B$5)'
        case(s, f'D{r}', f'=IF(OR(A{r}="",B{r}=""),"",IF({debut}>{fin},0,DATEDIF({debut},{fin},"m")))', fmt='0')
        case(s, f'E{r}', v[3], saisie=True, fmt='0.0')
        case(s, f'F{r}', f'=IF(A{r}="","",ROUND(D{r}*N(Paramètres!$B$7)+N(E{r}),1))', fmt='0.0')
        case(s, f'G{r}', f'=IF(A{r}="","",SUMIFS(Congés!$E$5:$E$504,Congés!$A$5:$A$504,A{r},Congés!$B$5:$B$504,"Congé annuel payé",Congés!$F$5:$F$504,"Validé"))', fmt='0.0')
        case(s, f'H{r}', f'=IF(A{r}="","",SUMIFS(Congés!$E$5:$E$504,Congés!$A$5:$A$504,A{r},Congés!$B$5:$B$504,"Congé annuel payé",Congés!$F$5:$F$504,"Demandé"))', fmt='0.0')
        case(s, f'I{r}', f'=IF(A{r}="","",ROUND(N(C{r})+F{r}-G{r},1))', fmt='0.0')
    s.conditional_formatting.add('I5:I104', FormulaRule(formula=['AND(ISNUMBER(I5),I5<0)'], fill=ROUGE))
    c = wb.create_sheet('Congés')
    c['A1'] = 'Demandes et congés'; c['A1'].font = TITRE
    entete(c, 4, ['Salarié', 'Type', 'Premier jour', 'Dernier jour', 'Jours décomptés', 'Statut', 'Remarque'], [18, 22, 14, 14, 14, 14, 30])
    exc = [('Salarié 1', 'Congé annuel payé', datetime.date(2026, 4, 6), datetime.date(2026, 4, 11), 'Validé'),
           ('Salarié 1', 'Congé annuel payé', datetime.date(2026, 8, 3), datetime.date(2026, 8, 8), 'Demandé'),
           ('Salarié 2', 'Autre absence', datetime.date(2026, 5, 4), datetime.date(2026, 5, 4), 'Validé')]
    for r in range(5, 505):
        v = exc[r - 5] if r - 5 < len(exc) else (None,) * 5
        case(c, f'A{r}', v[0], saisie=True); case(c, f'B{r}', v[1], saisie=True)
        case(c, f'C{r}', v[2], saisie=True, fmt=DATE); case(c, f'D{r}', v[3], saisie=True, fmt=DATE)
        case(c, f'E{r}', f'=IF(OR(C{r}="",D{r}=""),"",IF(D{r}<C{r},"Dates inversées",NETWORKDAYS.INTL(C{r},D{r},Paramètres!$B$10,Paramètres!$D$3:$D$32)))', fmt='0')
        case(c, f'F{r}', v[4], saisie=True); case(c, f'G{r}', None, saisie=True)
    dv = DataValidation(type='list', formula1='=Salariés!$A$5:$A$104', allow_blank=True); c.add_data_validation(dv); dv.add('A5:A504')
    dt = DataValidation(type='list', formula1='"Congé annuel payé,Autre absence"', allow_blank=True); c.add_data_validation(dt); dt.add('B5:B504')
    ds = DataValidation(type='list', formula1='"Demandé,Validé,Refusé"', allow_blank=True); c.add_data_validation(ds); ds.add('F5:F504')
    wb.properties.creator = 'Legantis'; wb.properties.lastModifiedBy = 'Legantis'   # pas de nom de personne dans les métadonnées
    wb.save(chemin)


# ── Auto : ordre de réparation imprimable et registre de l'atelier (01/01/2027) ────────────────────────────────────────────────
def auto(chemin):
    wb = Workbook()
    mode_emploi(wb, 'Ordre de réparation et registre d\'atelier', [
        '1. Feuille « Garage » : vos coordonnées, le taux de TVA que vous appliquez (case vide au départ, 0 si vous n\'en facturez pas) et la date du jour à utiliser pour repérer les retards.',
        '2. Feuille « Ordre » : un véhicule par ordre. Remplissez l\'entrée (client, véhicule, kilométrage, état), la demande du client, puis les lignes de main-d\'œuvre et de pièces. Faites signer avant de commencer.',
        '3. Un travail en plus se découvre en route ? Ajoutez-le dans « Travaux supplémentaires », appelez le client, notez sa réponse, la date et le moyen. Seules les lignes « Accepté » entrent dans le total.',
        '4. À la restitution : kilométrage de sortie, date, garantie que vous accordez, signature. Imprimez la feuille en deux exemplaires, un pour le client.',
        '5. Feuille « Registre » : une ligne par ordre, pour retrouver un véhicule et voir ce qui est en retard. Pour garder chaque ordre, enregistrez une copie du classeur à son numéro.',
        'Les valeurs déjà saisies sont un exemple fictif : remplacez-les par les vôtres. Ce fichier n\'est pas une facture.',
    ], ['Sources (consultées le 01/01/2027) : loi n° 31-08 édictant des mesures de protection du consommateur, articles 3 et 4, version publiée par le ministère de la Justice (adala.justice.gov.ma).',
        'Guide : https://legantis.net/logiciels/auto/ordre-de-reparation-garage/'])
    g = wb.create_sheet('Garage')
    g.column_dimensions['A'].width = 40; g.column_dimensions['B'].width = 34; g.column_dimensions['C'].width = 62
    g['A1'] = 'Votre garage'; g['A1'].font = TITRE
    for i, (lib, val, fmt, aide) in enumerate([('Nom du garage', 'Garage exemple', None, None), ('Adresse', 'Adresse du garage', None, None), ('Téléphone', None, None, None),
                                               ('ICE', None, '@', 'Identifiant commun de l\'entreprise'), ('Taux de TVA appliqué', None, '0%', 'À saisir : aucun taux n\'est proposé d\'office. 0 si vous ne facturez pas de TVA.'),
                                               ('Date du jour (pour les retards)', datetime.date(2027, 1, 15), DATE, 'À mettre à jour, ou écrivez =AUJOURDHUI()')], start=3):
        g.cell(row=i, column=1, value=lib).font = NORMAL
        case(g, f'B{i}', val, saisie=True, fmt=fmt)
        if aide: g.cell(row=i, column=3, value=aide).font = NOTE
    g['A10'] = '=IF(B7="","À FAIRE : saisissez votre taux de TVA (case B7), 0 si vous n\'en facturez pas.","")'
    g['A10'].font = Font(name='Arial', size=10, bold=True, color='A4161A')
    o = wb.create_sheet('Ordre')
    for col, l in zip('ABCDEFG', (15, 38, 10, 14, 15, 13, 17)): o.column_dimensions[col].width = l
    def titre(r, t):
        o.cell(row=r, column=1, value=t)
        for k in range(1, 8): o.cell(row=r, column=k).fill, o.cell(row=r, column=k).font = FOND_ENTETE, ENTETE
    def champ(r, lib, val=None, fmt=None, col='A', dest='B', fin=None):
        o[f'{col}{r}'] = lib; o[f'{col}{r}'].font = NORMAL
        case(o, f'{dest}{r}', val, saisie=True, fmt=fmt)
        o[f'{dest}{r}'].alignment = Alignment(horizontal='left', vertical='top', wrap_text=True)
        if fin:
            for k in range(ord(dest) + 1, ord(fin) + 1): case(o, f'{chr(k)}{r}', saisie=True)
            o.merge_cells(f'{dest}{r}:{fin}{r}')
    o['A1'] = 'ORDRE DE RÉPARATION'; o['A1'].font = TITRE
    o['A2'] = '=Garage!B3&" · "&Garage!B4&IF(Garage!B5="",""," · "&Garage!B5)&IF(Garage!B6="",""," · ICE "&Garage!B6)'; o['A2'].font = NOTE
    titre(4, 'Entrée du véhicule')
    champ(5, 'N° d\'ordre', 'OR-2027-001'); champ(5, 'Entré le', datetime.date(2027, 1, 11), DATE, 'D', 'E', 'G')
    champ(6, 'Client', 'Client exemple'); champ(6, 'Téléphone', None, '@', 'D', 'E', 'G')
    champ(7, 'Véhicule', 'Marque et modèle'); champ(7, 'Plaque', '00000-A-00', None, 'D', 'E', 'G')
    champ(8, 'Km à l\'entrée', 84200, '#,##0'); champ(8, 'Carburant', '1/2', '@', 'D', 'E', 'G')
    champ(9, 'État constaté', 'Rayure aile avant droite, pare-chocs intact', None, 'A', 'B', 'G')
    champ(10, 'Demande', 'Bruit au freinage, vidange', None, 'A', 'B', 'G'); o.row_dimensions[10].height = 30
    champ(11, 'Prêt prévu le', datetime.date(2027, 1, 13), DATE)
    titre(13, 'Travaux convenus')
    for i, t in enumerate(['Type', 'Désignation', 'Quantité', 'Prix unitaire HT', 'Total HT'], start=1):
        c = o.cell(row=14, column=i, value=t); c.font = Font(name='Arial', size=10, bold=True, color=ENCRE); c.border = CADRE; c.alignment = Alignment(wrap_text=True)
    ex = [('Main-d\'œuvre', 'Remplacement des plaquettes avant', 1.5, 200), ('Pièce', 'Jeu de plaquettes avant', 1, 350), ('Main-d\'œuvre', 'Vidange', 0.5, 200), ('Pièce', 'Huile et filtre', 1, 400)]
    for r in range(15, 27):
        v = ex[r - 15] if r - 15 < len(ex) else (None,) * 4
        case(o, f'A{r}', v[0], saisie=True); case(o, f'B{r}', v[1], saisie=True); case(o, f'C{r}', v[2], saisie=True, fmt='0.00'); case(o, f'D{r}', v[3], saisie=True, fmt='#,##0.00')
        case(o, f'E{r}', f'=IF(OR(C{r}="",D{r}=""),"",ROUND(C{r}*D{r},2))', fmt='#,##0.00')
    titre(28, 'Travaux supplémentaires (rien ne commence sans réponse du client)')
    for i, t in enumerate(['Réponse', 'Désignation', 'Quantité', 'Prix unitaire HT', 'Total HT', 'Date', 'Moyen'], start=1):
        c = o.cell(row=29, column=i, value=t); c.font = Font(name='Arial', size=10, bold=True, color=ENCRE); c.border = CADRE; c.alignment = Alignment(wrap_text=True)
    sup = [('Accepté', 'Disques avant', 2, 300, datetime.date(2027, 1, 12), 'Téléphone'), ('Refusé', 'Balais d\'essuie-glace', 1, 120, datetime.date(2027, 1, 12), 'Téléphone')]
    for r in range(30, 36):
        v = sup[r - 30] if r - 30 < len(sup) else (None,) * 6
        case(o, f'A{r}', v[0], saisie=True); case(o, f'B{r}', v[1], saisie=True); case(o, f'C{r}', v[2], saisie=True, fmt='0.00'); case(o, f'D{r}', v[3], saisie=True, fmt='#,##0.00')
        case(o, f'E{r}', f'=IF(OR(C{r}="",D{r}=""),"",ROUND(C{r}*D{r},2))', fmt='#,##0.00')
        case(o, f'F{r}', v[4], saisie=True, fmt=DATE); case(o, f'G{r}', v[5], saisie=True)
    for r, lib, f in ((37, 'Main-d\'œuvre HT', '=SUMIFS(E15:E26,A15:A26,"Main-d\'œuvre")'), (38, 'Pièces HT', '=SUMIFS(E15:E26,A15:A26,"Pièce")'), (39, 'Suppléments acceptés HT', '=SUMIFS(E30:E35,A30:A35,"Accepté")'),
                      (40, 'Total HT', '=SUM(E15:E26)+E39'), (41, 'TVA', '=IF(Garage!B7="","Taux à saisir",ROUND(E40*Garage!B7,2))'), (42, 'Total TTC', '=IF(Garage!B7="","Taux à saisir",E40+E41)')):
        o[f'B{r}'] = lib; o[f'B{r}'].font = Font(name='Arial', size=10, color=ENCRE, bold=r in (40, 42)); o[f'B{r}'].alignment = Alignment(horizontal='right')
        case(o, f'E{r}', f, fmt='#,##0.00', gras=r in (40, 42))
    o['A43'] = '=IF(SUMPRODUCT((E15:E26<>"")*(A15:A26=""))>0,"À VÉRIFIER : une ligne de travaux n\'a pas de type.",IF(SUMPRODUCT((B30:B35<>"")*(A30:A35=""))+COUNTIF(A30:A35,"En attente")>0,"À FAIRE : un supplément attend la réponse du client.",""))'
    o['A43'].font = Font(name='Arial', size=10, bold=True, color='A4161A')
    titre(45, 'Accord du client avant travaux')
    champ(46, 'Accepté le', None, DATE); champ(46, 'Moyen', None, None, 'D', 'E', 'G'); champ(47, 'Signature', None, None, 'A', 'B', 'G'); o.row_dimensions[47].height = 38
    titre(49, 'Restitution')
    champ(50, 'Rendu le', None, DATE); champ(50, 'Km à la sortie', None, '#,##0', 'D', 'E', 'G')
    champ(51, 'Garantie', None, None, 'A', 'B', 'G'); champ(52, 'Signature', None, None, 'A', 'B', 'G'); o.row_dimensions[52].height = 38
    o['A53'] = '=IF(AND(ISNUMBER(E50),ISNUMBER(B8)),IF(E50<B8,"À VÉRIFIER : le kilométrage de sortie est inférieur à celui de l\'entrée.",""),"")'
    o['A53'].font = Font(name='Arial', size=10, bold=True, color='A4161A')
    for liste, zone in (('"Main-d\'œuvre,Pièce"', 'A15:A26'), ('"En attente,Accepté,Refusé"', 'A30:A35'), ('"Sur place,Téléphone,WhatsApp,E-mail"', 'G30:G35'), ('"Sur place,Téléphone,WhatsApp,E-mail"', 'E46')):
        d = DataValidation(type='list', formula1=liste, allow_blank=True); o.add_data_validation(d); d.add(zone)
    o.print_area = 'A1:G53'; o.page_setup.orientation = 'portrait'; o.page_setup.paperSize = 9; o.page_setup.fitToWidth = 1; o.page_setup.fitToHeight = 1; o.sheet_properties.pageSetUpPr.fitToPage = True
    o.page_margins.left = o.page_margins.right = 0.4; o.page_margins.top = o.page_margins.bottom = 0.4
    t = wb.create_sheet('Registre')
    t['A1'] = 'Registre des ordres'; t['A1'].font = TITRE
    t['A2'] = '="En cours : "&COUNTIF(J5:J504,"En cours")&" · En retard : "&COUNTIF(J5:J504,"En retard")&" · Rendus : "&COUNTIF(J5:J504,"Rendu")'; t['A2'].font = NORMAL
    entete(t, 4, ['N° d\'ordre', 'Entré le', 'Plaque', 'Client', 'Téléphone', 'Travaux', 'Prêt prévu le', 'Rendu le', 'Total TTC', 'État'], [15, 13, 15, 22, 16, 36, 14, 13, 14, 13])
    exr = [('OR-2027-001', datetime.date(2027, 1, 11), '00000-A-00', 'Client exemple', None, 'Freins avant, vidange', datetime.date(2027, 1, 13), None, None),
           ('OR-2027-002', datetime.date(2027, 1, 12), '00000-B-00', 'Client exemple 2', None, 'Courroie', datetime.date(2027, 1, 20), None, None),
           ('OR-2027-003', datetime.date(2027, 1, 8), '00000-D-00', 'Client exemple 3', None, 'Révision', datetime.date(2027, 1, 9), datetime.date(2027, 1, 9), None)]
    for r in range(5, 505):
        v = exr[r - 5] if r - 5 < len(exr) else (None,) * 9
        for k, (val, fmt) in enumerate(zip(v, (None, DATE, None, None, '@', None, DATE, DATE, '#,##0.00'))): case(t, f'{"ABCDEFGHI"[k]}{r}', val, saisie=True, fmt=fmt)
        case(t, f'J{r}', f'=IF(A{r}="","",IF(H{r}<>"","Rendu",IF(AND(G{r}<>"",G{r}<Garage!$B$8),"En retard","En cours")))')
    t.conditional_formatting.add('J5:J504', FormulaRule(formula=['J5="En retard"'], fill=ROUGE))
    t.auto_filter.ref = 'A4:J504'
    for f in (g, t): f.page_setup.orientation = 'landscape'; f.page_setup.paperSize = 9; f.page_setup.fitToWidth = 1; f.page_setup.fitToHeight = 0; f.sheet_properties.pageSetUpPr.fitToPage = True
    wb.properties.creator = 'Legantis'; wb.properties.lastModifiedBy = 'Legantis'
    wb.save(chemin)

# ── Intervention : bon d'intervention, registre et visites préventives ────────────────────────────────────────────────────────
def intervention(chemin):
    wb = Workbook()
    mode_emploi(wb, 'Bon d\'intervention, registre et visites préventives', [
        '1. Feuille « Entreprise » : vos coordonnées, le taux de TVA que vous appliquez (case vide au départ, 0 si vous n\'en facturez pas) et la date du jour à utiliser pour repérer les retards.',
        '2. Feuille « Bon » : un bon par intervention. Avant de partir, remplissez le client, le lieu, l\'équipement et la demande.',
        '3. Sur place : heures de début et de fin (la durée se calcule, même après minuit), constat, travaux réalisés, pièces. Pour chaque ligne, choisissez « Oui » si elle est à facturer, « Non » si elle est comprise dans un contrat ou une garantie.',
        '4. Vous emportez un appareil ? Remplissez « Matériel emporté » et laissez un exemplaire au client : il fixe la date. Complétez la date de retour quand vous le rendez.',
        '5. Faites signer, puis imprimez la feuille en deux exemplaires. Pour garder chaque bon, enregistrez une copie du classeur à son numéro.',
        '6. Feuille « Registre » : une ligne par bon, pour voir ce qui reste à planifier, à faire ou à faire signer. Feuille « Préventif » : une ligne par équipement à entretenir ; la prochaine visite se calcule.',
        'Les valeurs déjà saisies sont un exemple fictif : remplacez-les par les vôtres. Ce fichier n\'est pas une facture.',
    ], ['Sources (consultées le 01/01/2027) : loi n° 31-08 édictant des mesures de protection du consommateur, articles 4, 70 et 73, version publiée par le ministère de la Justice (adala.justice.gov.ma).',
        'Guide : https://legantis.net/logiciels/intervention/bon-d-intervention/'])
    alerte = Font(name='Arial', size=10, bold=True, color='A4161A'); gras = Font(name='Arial', size=10, bold=True, color=ENCRE)
    g = wb.create_sheet('Entreprise')
    g.column_dimensions['A'].width = 40; g.column_dimensions['B'].width = 34; g.column_dimensions['C'].width = 62
    g['A1'] = 'Votre entreprise'; g['A1'].font = TITRE
    for i, (lib, val, fmt, aide) in enumerate([('Nom de l\'entreprise', 'Entreprise exemple', None, None), ('Adresse', 'Adresse de l\'entreprise', None, None), ('Téléphone', None, '@', None),
                                               ('ICE', None, '@', 'Identifiant commun de l\'entreprise'), ('Taux de TVA appliqué', None, '0%', 'À saisir : aucun taux n\'est proposé d\'office. 0 si vous ne facturez pas de TVA.'),
                                               ('Date du jour (pour les retards)', datetime.date(2027, 1, 15), DATE, 'À mettre à jour, ou écrivez =AUJOURDHUI()')], start=3):
        g.cell(row=i, column=1, value=lib).font = NORMAL
        case(g, f'B{i}', val, saisie=True, fmt=fmt)
        if aide: g.cell(row=i, column=3, value=aide).font = NOTE
    g['A10'] = '=IF(B7="","À FAIRE : saisissez votre taux de TVA (case B7), 0 si vous n\'en facturez pas.","")'; g['A10'].font = alerte
    o = wb.create_sheet('Bon')
    for col, l in zip('ABCDEFG', (16, 38, 10, 14, 15, 13, 17)): o.column_dimensions[col].width = l
    def titre(r, t):
        o.cell(row=r, column=1, value=t)
        for k in range(1, 8): o.cell(row=r, column=k).fill, o.cell(row=r, column=k).font = FOND_ENTETE, ENTETE
    def champ(r, lib, val=None, fmt=None, col='A', dest='B', fin=None):
        o[f'{col}{r}'] = lib; o[f'{col}{r}'].font = NORMAL; o[f'{col}{r}'].alignment = Alignment(vertical='top')
        case(o, f'{dest}{r}', val, saisie=True, fmt=fmt)
        o[f'{dest}{r}'].alignment = Alignment(horizontal='left', vertical='top', wrap_text=True)
        if fin:
            for k in range(ord(dest) + 1, ord(fin) + 1): case(o, f'{chr(k)}{r}', saisie=True)
            o.merge_cells(f'{dest}{r}:{fin}{r}')
    def colonnes(r, noms):
        for i, t in enumerate(noms, start=1):
            c = o.cell(row=r, column=i, value=t); c.font = gras; c.border = CADRE; c.alignment = Alignment(wrap_text=True)
    o['A1'] = 'BON D\'INTERVENTION'; o['A1'].font = TITRE
    o['A2'] = '=Entreprise!B3&" · "&Entreprise!B4&IF(Entreprise!B5="",""," · "&Entreprise!B5)&IF(Entreprise!B6="",""," · ICE "&Entreprise!B6)'; o['A2'].font = NOTE
    titre(4, 'Client et équipement')
    champ(5, 'N° du bon', 'BI-2027-001'); champ(5, 'Prévu le', datetime.date(2027, 1, 12), DATE, 'D', 'E', 'G')
    champ(6, 'Client', 'Client exemple'); champ(6, 'Téléphone', None, '@', 'D', 'E', 'G')
    champ(7, 'Lieu', 'Adresse du site, étage, personne à demander', None, 'A', 'B', 'G')
    champ(8, 'Équipement', 'Climatiseur mural, bureau 2'); champ(8, 'N° de série', None, '@', 'D', 'E', 'G')
    champ(9, 'Type', 'Dépannage'); champ(9, 'Contrat', None, '@', 'D', 'E', 'G')
    champ(10, 'Demande', 'Ne refroidit plus depuis deux jours', None, 'A', 'B', 'G'); o.row_dimensions[10].height = 28
    titre(12, 'Temps passé')
    colonnes(13, ['Date', 'Technicien', 'Début', 'Fin', 'Pause (min)', 'Durée (h)'])
    for r in range(14, 18):
        v = (datetime.date(2027, 1, 12), 'Technicien exemple', datetime.time(9, 0), datetime.time(11, 45), 15) if r == 14 else (None,) * 5
        for col, val, fmt in zip('ABCDE', v, (DATE, None, 'HH:MM', 'HH:MM', '0')): case(o, f'{col}{r}', val, saisie=True, fmt=fmt)
        case(o, f'F{r}', f'=IF(OR(C{r}="",D{r}=""),"",ROUND(MOD(D{r}-C{r},1)*24-N(E{r})/60,2))', fmt='0.00')
    o['E18'] = 'Total (h)'; o['E18'].font = gras; case(o, 'F18', '=SUM(F14:F17)', fmt='0.00', gras=True)
    titre(20, 'Constat et travaux')
    champ(21, 'Constat', 'Filtre colmaté, condensateur encrassé', None, 'A', 'B', 'G'); champ(22, 'Travaux réalisés', 'Nettoyage complet, filtre remplacé, essai de 20 minutes', None, 'A', 'B', 'G')
    champ(23, 'À prévoir', 'Nettoyage du filtre tous les trois mois', None, 'A', 'B', 'G')
    for r in (21, 22, 23): o.row_dimensions[r].height = 28
    titre(25, 'Main-d\'œuvre, déplacement et pièces')
    colonnes(26, ['À facturer', 'Désignation', 'Quantité', 'Prix unitaire HT', 'Total HT'])
    ex = [('Oui', 'Main-d\'œuvre (heures ci-dessus)', '=F18', 200), ('Oui', 'Déplacement', 1, 100), ('Oui', 'Filtre', 2, 75), ('Non', 'Joint, compris dans le contrat', 1, 40)]
    for r in range(27, 35):
        v = ex[r - 27] if r - 27 < len(ex) else (None,) * 4
        case(o, f'A{r}', v[0], saisie=True); case(o, f'B{r}', v[1], saisie=True); case(o, f'C{r}', v[2], saisie=r != 27, fmt='0.00'); case(o, f'D{r}', v[3], saisie=True, fmt='#,##0.00')
        case(o, f'E{r}', f'=IF(OR(C{r}="",D{r}=""),"",ROUND(C{r}*D{r},2))', fmt='#,##0.00')
    for r, lib, f in ((35, 'Total à facturer HT', '=SUMIFS(E27:E34,A27:A34,"Oui")'), (36, 'TVA', '=IF(Entreprise!B7="","Taux à saisir",ROUND(E35*Entreprise!B7,2))'), (37, 'Total à facturer TTC', '=IF(Entreprise!B7="","Taux à saisir",E35+E36)')):
        o[f'B{r}'] = lib; o[f'B{r}'].font = Font(name='Arial', size=10, color=ENCRE, bold=r != 36); o[f'B{r}'].alignment = Alignment(horizontal='right')
        case(o, f'E{r}', f, fmt='#,##0.00', gras=r != 36)
    o['A38'] = '=IF(COUNTIF(F14:F17,"<0")>0,"À VÉRIFIER : une pause dépasse la durée de l\'intervention.",IF(SUMPRODUCT((E27:E34<>"")*(A27:A34=""))>0,"À FAIRE : une ligne chiffrée n\'indique pas si elle est à facturer.",""))'
    o['A38'].font = alerte
    titre(40, 'Résultat')
    champ(41, 'État', 'Terminé'); champ(41, 'Revenir le', None, DATE, 'D', 'E', 'G')
    titre(43, 'Matériel emporté (un exemplaire reste au client)')
    champ(44, 'Appareil', None, None, 'A', 'B', 'G')
    champ(45, 'Emporté le', None, DATE); champ(45, 'Rendu le', None, DATE, 'D', 'E', 'G')
    o['A46'] = '=IF(AND(B44<>"",B45=""),"À FAIRE : écrivez la date à laquelle l\'appareil est emporté.",IF(AND(ISNUMBER(B45),ISNUMBER(E45)),IF(E45<B45,"À VÉRIFIER : la date de retour précède la date d\'enlèvement.",""),""))'
    o['A46'].font = alerte
    titre(48, 'Signatures')
    champ(49, 'Technicien'); champ(49, 'Client', None, None, 'D', 'E', 'G'); champ(50, 'Signature'); champ(50, 'Signature', None, None, 'D', 'E', 'G'); o.row_dimensions[50].height = 42
    for liste, zone in (('"Dépannage,Entretien préventif,Installation,Autre"', 'B9'), ('"Oui,Non"', 'A27:A34'), ('"Terminé,À revoir,En attente de pièce"', 'B41')):
        d = DataValidation(type='list', formula1=liste, allow_blank=True); o.add_data_validation(d); d.add(zone)
    o.print_area = 'A1:G50'; o.page_setup.orientation = 'portrait'; o.page_setup.paperSize = 9; o.page_setup.fitToWidth = 1; o.page_setup.fitToHeight = 1; o.sheet_properties.pageSetUpPr.fitToPage = True
    o.page_margins.left = o.page_margins.right = 0.4; o.page_margins.top = o.page_margins.bottom = 0.4
    t = wb.create_sheet('Registre')
    t['A1'] = 'Registre des bons'; t['A1'].font = TITRE
    t['A2'] = '="À planifier : "&COUNTIF(J5:J504,"À planifier")&" · En retard : "&COUNTIF(J5:J504,"En retard")&" · À faire signer : "&COUNTIF(J5:J504,"À faire signer")'; t['A2'].font = NORMAL
    entete(t, 4, ['N° du bon', 'Demandé le', 'Client', 'Équipement', 'Technicien', 'Prévu le', 'Fait le', 'Signé', 'Total TTC', 'État'], [15, 13, 24, 30, 20, 13, 13, 9, 14, 16])
    exr = [('BI-2027-001', datetime.date(2027, 1, 11), 'Client exemple', 'Climatiseur mural', 'Technicien exemple', datetime.date(2027, 1, 12), datetime.date(2027, 1, 12), 'Oui', None),
           ('BI-2027-002', datetime.date(2027, 1, 12), 'Client exemple 2', 'Chauffe-eau', 'Technicien exemple', datetime.date(2027, 1, 13), datetime.date(2027, 1, 13), 'Non', None),
           ('BI-2027-003', datetime.date(2027, 1, 12), 'Client exemple 3', 'Onduleur', 'Technicien exemple', datetime.date(2027, 1, 14), None, None, None),
           ('BI-2027-004', datetime.date(2027, 1, 14), 'Client exemple 4', 'Portail automatique', 'Technicien exemple', datetime.date(2027, 1, 20), None, None, None),
           ('BI-2027-005', datetime.date(2027, 1, 15), 'Client exemple 5', 'Pompe', None, None, None, None, None)]
    for r in range(5, 505):
        v = exr[r - 5] if r - 5 < len(exr) else (None,) * 9
        for k, (val, fmt) in enumerate(zip(v, (None, DATE, None, None, None, DATE, DATE, None, '#,##0.00'))): case(t, f'{"ABCDEFGHI"[k]}{r}', val, saisie=True, fmt=fmt)
        case(t, f'J{r}', f'=IF(A{r}="","",IF(G{r}<>"",IF(H{r}="Oui","Terminé","À faire signer"),IF(F{r}="","À planifier",IF(F{r}<Entreprise!$B$8,"En retard","Planifié"))))')
    d = DataValidation(type='list', formula1='"Oui,Non"', allow_blank=True); t.add_data_validation(d); d.add('H5:H504')
    t.conditional_formatting.add('J5:J504', FormulaRule(formula=['J5="En retard"'], fill=ROUGE))
    t.auto_filter.ref = 'A4:J504'
    p = wb.create_sheet('Préventif')
    p['A1'] = 'Visites préventives'; p['A1'].font = TITRE
    p['A2'] = '="En retard : "&COUNTIF(G5:G204,"En retard")&" · Dans les 30 jours : "&COUNTIF(G5:G204,"Dans les 30 jours")'; p['A2'].font = NORMAL
    entete(p, 4, ['Client', 'Équipement', 'Lieu', 'Tous les (mois)', 'Dernière visite', 'Prochaine visite', 'État'], [26, 32, 30, 12, 15, 16, 19])
    exp = [('Client exemple', 'Climatiseur mural', 'Bureau 2', 6, datetime.date(2026, 7, 10)), ('Client exemple 2', 'Chauffe-eau', 'Cuisine', 12, datetime.date(2026, 2, 5)), ('Client exemple 3', 'Onduleur', 'Local technique', 3, datetime.date(2026, 11, 30))]
    for r in range(5, 205):
        v = exp[r - 5] if r - 5 < len(exp) else (None,) * 5
        for col, val, fmt in zip('ABCDE', v, (None, None, None, '0', DATE)): case(p, f'{col}{r}', val, saisie=True, fmt=fmt)
        case(p, f'F{r}', f'=IF(OR(D{r}="",E{r}=""),"",EDATE(E{r},D{r}))', fmt=DATE)
        case(p, f'G{r}', f'=IF(F{r}="","",IF(F{r}<Entreprise!$B$8,"En retard",IF(F{r}<=Entreprise!$B$8+30,"Dans les 30 jours","À jour")))')
    p.conditional_formatting.add('G5:G204', FormulaRule(formula=['G5="En retard"'], fill=ROUGE))
    p.auto_filter.ref = 'A4:G204'
    for f in (g, t, p): f.page_setup.orientation = 'landscape'; f.page_setup.paperSize = 9; f.page_setup.fitToWidth = 1; f.page_setup.fitToHeight = 0; f.sheet_properties.pageSetUpPr.fitToPage = True
    wb.properties.creator = 'Legantis'; wb.properties.lastModifiedBy = 'Legantis'
    wb.save(chemin)


# ── BTP : attachement de travaux (métré du mois, quantités cumulées, délais de l'article 61 du CCAG-T) ────────────────────────
def btp(chemin):
    wb = Workbook()
    mode_emploi(wb, 'Attachement de travaux', [
        '1. Feuille « Marché » : le marché, la période, votre taux de TVA (case vide au départ) et les dates de remise. Les deux délais proposés, 30 et 15 jours, sont ceux des marchés publics de travaux ; dans un marché privé, écrivez ceux de votre contrat.',
        '2. Feuille « Attachement » : recopiez le bordereau (numéro, désignation, unité, quantité du marché, prix unitaire) et les quantités déjà attachées les mois précédents. Écrivez les numéros de prix exactement de la même façon partout.',
        '3. Feuille « Métré » : une ligne par mesure prise sur le chantier. La quantité se calcule (nombre × longueur × largeur × hauteur) ; une case vide ne compte pas. Pour déduire une ouverture, écrivez un nombre négatif.',
        '4. Un ouvrage sera caché ensuite (fouille, ferraillage, canalisation) ? Choisissez « Oui » et écrivez avec qui le relevé a été fait. Sans cela, le classeur vous le rappelle.',
        '5. La quantité du mois, le cumul et les montants se calculent dans « Attachement ». Imprimez la feuille, signez, remettez-la contre accusé de réception et écrivez la date dans « Marché ».',
        '6. Le mois suivant : enregistrez une copie du classeur, recopiez la colonne « Cumul » dans « Antérieure » (coller les valeurs), puis videz le métré.',
        'Les valeurs déjà saisies sont un exemple fictif, prix compris : remplacez-les par les vôtres. Le classeur ne calcule ni révision des prix, ni retenue de garantie, ni avance : elles relèvent du décompte et de votre marché.',
    ], ['Source (consultée le 01/01/2027) : cahier des clauses administratives générales applicables aux marchés de travaux (CCAG-T), décret n° 2-14-394 du 13 mai 2016, article 61, version arabe publiée par le ministère de la Justice (adala.justice.gov.ma).',
        'Guide : https://legantis.net/logiciels/btp/attachement-de-travaux-maroc/'])
    alerte = Font(name='Arial', size=10, bold=True, color='A4161A'); gras = Font(name='Arial', size=10, bold=True, color=ENCRE)
    m = wb.create_sheet('Marché')
    m.column_dimensions['A'].width = 54; m.column_dimensions['B'].width = 36; m.column_dimensions['C'].width = 70
    m['A1'] = 'Le marché et les délais'; m['A1'].font = TITRE
    for r, lib, val, fmt, aide in [(3, 'Marché n°', '01/2027 (exemple)', '@', None), (4, 'Objet', 'Construction d\'un bâtiment (exemple)', None, None), (5, 'Maître d\'ouvrage', 'Maître d\'ouvrage exemple', None, None),
                                   (6, 'Maître d\'œuvre', 'Maître d\'œuvre exemple', None, None), (7, 'Entreprise', 'Entreprise exemple', None, None), (8, 'Attachement n°', 3, '0', None),
                                   (9, 'Travaux exécutés jusqu\'au', datetime.date(2027, 1, 31), DATE, None), (10, 'Taux de TVA', None, '0%', 'À saisir : aucun taux n\'est proposé d\'office. 0 si vous ne facturez pas de TVA.'),
                                   (12, 'Date du jour', datetime.date(2027, 2, 20), DATE, 'À mettre à jour, ou écrivez =AUJOURDHUI()'), (13, 'Délai du maître d\'ouvrage pour répondre (jours)', 30, '0', 'Marché public : 30 jours au plus (CCAG-T, article 61). Marché privé : le délai de votre contrat.'),
                                   (14, 'Délai de l\'entreprise après rectification (jours)', 15, '0', 'Marché public : 15 jours (CCAG-T, article 61). Marché privé : le délai de votre contrat.'),
                                   (16, 'Remis contre accusé de réception le', datetime.date(2027, 2, 1), DATE, None), (17, 'Accord ou rectification reçu le', None, DATE, 'Vide tant que vous n\'avez rien reçu.'),
                                   (18, 'Le retour contient-il des rectifications ?', None, None, None), (19, 'Votre réponse aux rectifications, envoyée le', None, DATE, 'Marché public : le délai de 30 jours se compte de la remise ou, le cas échéant, de la présentation des attachements rectifiés.')]:
        m.cell(row=r, column=1, value=lib).font = NORMAL
        case(m, f'B{r}', val, saisie=True, fmt=fmt); m[f'B{r}'].alignment = Alignment(horizontal='left', wrap_text=True)
        if aide: m.cell(row=r, column=3, value=aide).font = NOTE
    m['A21'] = 'Réponse du maître d\'ouvrage attendue au plus tard le'; case(m, 'B21', '=IF(B16="","",B16+B13)', fmt=DATE, gras=True)
    m['A22'] = 'Votre réponse à envoyer au plus tard le'; case(m, 'B22', '=IF(OR(B17="",B18<>"Oui"),"",B17+B14)', fmt=DATE, gras=True)
    m['A23'] = 'Où en est l\'attachement'
    case(m, 'B23', '=IF(B16="","À remettre",IF(B17="",IF(B12>B21,"Délai du maître d\'ouvrage passé","En attente de réponse"),IF(B18<>"Oui","Accepté",IF(B19<>"","Réponse envoyée",IF(B12>B22,"Votre délai de réponse est passé","Réponse à envoyer")))))', gras=True)
    for r in (21, 22, 23): m[f'A{r}'].font = gras; m[f'B{r}'].alignment = Alignment(horizontal='left')
    m['A25'] = '=IF(B10="","À FAIRE : saisissez votre taux de TVA (case B10), 0 si vous n\'en facturez pas.","")'; m['A25'].font = alerte
    d = DataValidation(type='list', formula1='"Oui,Non"', allow_blank=True); m.add_data_validation(d); d.add('B18')
    a = wb.create_sheet('Attachement')
    for col, l in zip('ABCDEFGHIJK', (9, 36, 8, 11, 12, 12, 12, 12, 9, 15, 15)): a.column_dimensions[col].width = l
    def titre(r, t):
        a.cell(row=r, column=1, value=t)
        for k in range(1, 12): a.cell(row=r, column=k).fill, a.cell(row=r, column=k).font = FOND_ENTETE, ENTETE
    def colonnes(r, noms):
        for i, t in enumerate(noms, start=1):
            c = a.cell(row=r, column=i, value=t); c.font = gras; c.border = CADRE; c.alignment = Alignment(wrap_text=True, vertical='center')
        a.row_dimensions[r].height = 28
    a['A1'] = '="ATTACHEMENT DE TRAVAUX N° "&Marché!B8'; a['A1'].font = TITRE
    a['A2'] = '="Marché "&Marché!B3&" · "&Marché!B4'; a['A3'] = '="Entreprise : "&Marché!B7&" · Maître d\'ouvrage : "&Marché!B5&" · Travaux exécutés jusqu\'au "&TEXT(DAY(Marché!B9),"00")&"/"&TEXT(MONTH(Marché!B9),"00")&"/"&YEAR(Marché!B9)'
    a['A2'].font = NORMAL; a['A3'].font = NOTE
    titre(5, '1. Travaux terminés')
    colonnes(6, ['N° prix', 'Désignation', 'Unité', 'Quantité du marché', 'Prix unitaire HT', 'Antérieure', 'Du mois', 'Cumul', '% fait', 'Montant du mois HT', 'Montant cumulé HT'])
    ex = [('1.1', 'Fouilles en rigoles', 'm³', 120, 60, 90), ('1.2', 'Béton de propreté', 'm³', 10, 900, 6), ('1.10', 'Béton armé pour semelles', 'm³', 40, 1800, 12), ('2.1', 'Maçonnerie', 'm²', 300, 110, 0)]
    for r in range(7, 27):
        v = ex[r - 7] if r - 7 < len(ex) else (None,) * 6
        for col, val, fmt in zip('ABCDEF', v, ('@', None, None, '#,##0.00', '#,##0.00', '#,##0.000')): case(a, f'{col}{r}', val, saisie=True, fmt=fmt)
        case(a, f'G{r}', f'=IF(A{r}="","",SUMPRODUCT((Métré!$B$5:$B$304=A{r})*1,Métré!$H$5:$H$304))', fmt='#,##0.000')
        case(a, f'H{r}', f'=IF(A{r}="","",N(F{r})+G{r})', fmt='#,##0.000')
        case(a, f'I{r}', f'=IF(OR(A{r}="",N(D{r})=0),"",H{r}/D{r})', fmt='0%')
        case(a, f'J{r}', f'=IF(A{r}="","",ROUND(G{r}*E{r},2))', fmt='#,##0.00'); case(a, f'K{r}', f'=IF(A{r}="","",ROUND(H{r}*E{r},2))', fmt='#,##0.00')
    for r, lib, fj, fk in ((27, 'Total HT', '=SUM(J7:J26)', '=SUM(K7:K26)'), (28, 'TVA', *(f'=IF(Marché!$B$10="","Taux à saisir",ROUND({c}27*Marché!$B$10,2))' for c in 'JK')), (29, 'Total TTC', *(f'=IF(Marché!$B$10="","Taux à saisir",{c}27+{c}28)' for c in 'JK'))):
        a[f'I{r}'] = lib; a[f'I{r}'].font = Font(name='Arial', size=10, color=ENCRE, bold=r != 28); a[f'I{r}'].alignment = Alignment(horizontal='right')
        case(a, f'J{r}', fj, fmt='#,##0.00', gras=r != 28); case(a, f'K{r}', fk, fmt='#,##0.00', gras=r != 28)
    a['A30'] = '=IF(COUNTIF(Métré!L5:L304,"Prix absent*")>0,"À VÉRIFIER : une mesure porte un numéro de prix absent du bordereau.",IF(COUNTIF(Métré!L5:L304,"Relevé*")>0,"À FAIRE : un ouvrage caché n\'a pas de relevé à deux.",IF(SUMPRODUCT((A7:A26<>"")*(MATCH(A7:A26&"",A7:A26&"",0)<>ROW(A7:A26)-6))>0,"À VÉRIFIER : un numéro de prix figure deux fois dans le bordereau.",IF(COUNTIF(I7:I26,">1")>0,"À VÉRIFIER : une quantité cumulée dépasse celle du marché.",""))))'
    a['A30'].font = alerte
    a.conditional_formatting.add('I7:I26', FormulaRule(formula=['AND(ISNUMBER(I7),I7>1)'], fill=ROUGE))
    def bloc(r0, t, noms, exemple, n):
        titre(r0, t); colonnes(r0 + 1, noms)
        a.merge_cells(f'E{r0 + 1}:K{r0 + 1}')
        for r in range(r0 + 2, r0 + 2 + n):
            v = exemple if r == r0 + 2 else (None,) * 5
            for col, val, fmt in zip('ABCDE', v, ('@', None, None, '#,##0.00', None)): case(a, f'{col}{r}', val, saisie=True, fmt=fmt)
            for col in 'FGHIJK': case(a, f'{col}{r}', saisie=True)
            a.merge_cells(f'E{r}:K{r}')
    bloc(32, '2. Travaux non terminés', ['N° prix', 'Désignation', 'Unité', 'Quantité', 'État constaté'], ('2.1', 'Maçonnerie, façade sud', 'm²', 15, 'Montée à mi-hauteur'), 4)
    bloc(39, '3. Approvisionnements sur le chantier', ['N° prix', 'Désignation', 'Unité', 'Quantité', 'Bon de livraison, lieu de stockage'], ('1.10', 'Acier HA 12', 'kg', 800, 'BL exemple, zone de stockage est'), 4)
    titre(46, 'Signatures')
    for col, fin, t in (('A', 'B', 'L\'entreprise'), ('C', 'F', 'Le maître d\'œuvre'), ('G', 'K', 'L\'agent chargé du suivi, pour le maître d\'ouvrage')):
        a[f'{col}47'] = t; a[f'{col}47'].font = NORMAL
        for k in range(ord(col), ord(fin) + 1): case(a, f'{chr(k)}48', saisie=True)
        a.merge_cells(f'{col}47:{fin}47'); a.merge_cells(f'{col}48:{fin}48')
    a.row_dimensions[48].height = 48
    a.print_area = 'A1:K48'; a.page_setup.orientation = 'portrait'; a.page_setup.paperSize = 9; a.page_setup.fitToWidth = 1; a.page_setup.fitToHeight = 1; a.sheet_properties.pageSetUpPr.fitToPage = True
    a.page_margins.left = a.page_margins.right = 0.4; a.page_margins.top = a.page_margins.bottom = 0.4
    t = wb.create_sheet('Métré')
    t['A1'] = 'Métré du mois'; t['A1'].font = TITRE
    t['A2'] = 'Une ligne par mesure. Nombre négatif pour déduire. Le numéro de prix s\'écrit comme dans le bordereau.'; t['A2'].font = NOTE
    entete(t, 4, ['Date', 'N° prix', 'Endroit', 'Nombre', 'Longueur', 'Largeur', 'Hauteur', 'Quantité', 'Sera caché ?', 'Relevé fait avec', 'Photos', 'À vérifier'], [13, 9, 32, 10, 11, 10, 10, 12, 10, 34, 14, 30])
    J = datetime.date
    exm = [(J(2027, 1, 12), '1.1', 'File A', 2, 12, 0.6, 1, 'Oui', 'Agent de suivi et maître d\'œuvre', '1 à 4'), (J(2027, 1, 14), '1.2', 'File A', 2, 12, 0.6, 0.1, 'Oui', 'Agent de suivi et maître d\'œuvre', '5'),
           (J(2027, 1, 20), '1.10', 'Semelles S1 à S6', 6, 1.2, 1.2, 0.4, 'Oui', 'Agent de suivi et maître d\'œuvre', '6 à 11'), (J(2027, 1, 28), '2.1', 'Façade nord', 1, 12, None, 3, 'Non', None, None), (J(2027, 1, 28), '2.1', 'Façade nord, fenêtres à déduire', -2, 1.2, None, 1.5, 'Non', None, None)]
    for r in range(5, 305):
        v = exm[r - 5] if r - 5 < len(exm) else (None,) * 10
        for col, val, fmt in zip('ABCDEFGIJK', v, (DATE, '@', None, '0.00', '0.00', '0.00', '0.00', None, None, '@')): case(t, f'{col}{r}', val, saisie=True, fmt=fmt)
        case(t, f'H{r}', f'=IF(D{r}="","",ROUND(D{r}*IF(E{r}="",1,E{r})*IF(F{r}="",1,F{r})*IF(G{r}="",1,G{r}),3))', fmt='#,##0.000')
        case(t, f'L{r}', f'=IF(D{r}="","",IF(SUMPRODUCT((Attachement!$A$7:$A$26=B{r})*(B{r}<>""))=0,"Prix absent du bordereau",IF(AND(I{r}="Oui",J{r}=""),"Relevé à deux à faire","")))')
    d = DataValidation(type='list', formula1='"Oui,Non"', allow_blank=True); t.add_data_validation(d); d.add('I5:I304')
    t.conditional_formatting.add('L5:L304', FormulaRule(formula=['L5<>""'], fill=ROUGE))
    t.auto_filter.ref = 'A4:L304'
    w = wb["Mode d'emploi"]; w.page_setup.paperSize = 9; w.page_setup.orientation = 'landscape'; w.page_setup.fitToWidth = 1; w.page_setup.fitToHeight = 0; w.sheet_properties.pageSetUpPr.fitToPage = True
    for f in (m, t): f.page_setup.orientation = 'landscape'; f.page_setup.paperSize = 9; f.page_setup.fitToWidth = 1; f.page_setup.fitToHeight = 0; f.sheet_properties.pageSetUpPr.fitToPage = True
    wb.properties.creator = 'Legantis'; wb.properties.lastModifiedBy = 'Legantis'
    wb.save(chemin)


# ── Syndic : grille de comparaison de logiciels (01/01/2027) ─────────────────────────────────────────────────────────────────────
# Aucun nom d'éditeur, aucune note remplie d'avance. Les seuils du décret n° 2.23.700 sont des cases modifiables, avec leur source.
CRITERES_SYNDIC = [
    ('Lots et charges', 'Contrôle des quotes-parts', 'Saisissez un lot faux exprès : le logiciel signale-t-il que la somme ne fait plus le total du règlement ?', 3),
    ('Lots et charges', 'Plusieurs clés de répartition', 'Faites répartir une dépense d\'ascenseur entre les seuls lots qu\'elle concerne (loi 18-00, art. 36).', 2),
    ('Lots et charges', 'Appels de fonds par lot', 'Lancez un appel sur un budget voté, à la période décidée par l\'assemblée (art. 24).', 3),
    ('Lots et charges', 'Reçu et paiement partiel', 'Encaissez la moitié d\'un appel : obtenez-vous un reçu et un solde juste (art. 26) ?', 3),
    ('Lots et charges', 'Situation d\'un copropriétaire', 'Demandez le compte d\'un copropriétaire à une date passée.', 3),
    ('Comptabilité', 'Budget comparé au réalisé', 'Affichez le budget voté en face des dépenses de l\'exercice (art. 24).', 2),
    ('Comptabilité', 'Plan comptable, journal et grand livre', 'Ouvrez le journal : les comptes sont-ils ceux du décret n° 2.23.700 (annexe 2) ?', 2),
    ('Comptabilité', 'États de fin d\'exercice', 'Faites sortir les états qui correspondent à vos recettes (feuille « Copropriété »).', 2),
    ('Comptabilité', 'Rapprochement avec la banque', 'Pointez trois lignes d\'un relevé bancaire avec les écritures.', 1),
    ('Assemblées', 'Convocation et preuve d\'envoi', 'Demandez ce que le logiciel envoie, et quelle preuve vous gardez (art. 16 quinquies).', 2),
    ('Assemblées', 'Présence, mandats et voix', 'Notez un présent, un représenté et un absent : les quotes-parts suivent-elles (art. 16 nonies et 16 decies) ?', 2),
    ('Assemblées', 'Procès-verbal retrouvé', 'Retrouvez une décision votée l\'an dernier et son procès-verbal.', 2),
    ('Copropriétaires', 'Accès des copropriétaires', 'Connectez-vous comme un copropriétaire : que voit-il, et que ne voit-il pas ?', 1),
    ('Copropriétaires', 'Français et arabe', 'Changez la langue, puis imprimez un appel de fonds en arabe.', 1),
    ('Copropriétaires', 'Usage au téléphone', 'Refaites un encaissement depuis votre propre téléphone.', 1),
    ('Données et contrat', 'Export complet', 'Exportez lots, soldes, écritures et pièces, puis ouvrez les fichiers sans le logiciel (art. 28).', 3),
    ('Données et contrat', 'Droits de chaque personne', 'Créez un accès qui consulte sans pouvoir modifier.', 1),
    ('Données et contrat', 'Reprise de vos données', 'Faites reprendre cinq lots et leurs soldes depuis votre fichier actuel.', 2),
    ('Données et contrat', 'Fin du contrat', 'Lisez la clause : durée, préavis, délai pour récupérer les données, puis suppression.', 3),
    ('Données et contrat', 'Prix écrit en entier', 'Demandez par écrit ce qui est compris, ce qui est en option et ce qui change avec le nombre de lots.', 3),
]


def choix_syndic(chemin):
    wb = Workbook()
    mode_emploi(wb, 'Comparer des logiciels de syndic', [
        '1. Feuille « Copropriété » : nom, nombre de lots, recettes de l\'exercice et nom des trois logiciels comparés. La feuille indique les états comptables que le décret n° 2.23.700 attache à vos recettes.',
        '2. Feuille « Grille » : réglez l\'importance de chaque critère pour vous. 3 = indispensable, 2 = important, 1 = utile, 0 = ne compte pas.',
        '3. Pendant chaque démonstration, faites l\'essai décrit, puis notez ce que vous avez vu. 2 = vu et satisfaisant, 1 = vu en partie, 0 = absent ou seulement promis.',
        '4. Feuille « Résultat » : le pourcentage tient compte de l\'importance. Un critère indispensable noté 0 est signalé, quel que soit le pourcentage.',
        'Notez seulement ce que vous avez vu fonctionner. Cinq lignes libres, en bas de la grille, reçoivent vos propres critères.',
    ], ['Sources (consultées le 01/01/2027) : loi n° 18-00 relative au statut de la copropriété des immeubles bâtis, modifiée par les lois n° 106-12 et n° 39-24, articles 16 quinquies, 16 nonies, 16 decies, 24, 26, 28 et 36 ; décret n° 2.23.700 du 23 janvier 2025, Bulletin officiel n° 7391 du 31 mars 2025 (texte arabe, adala.justice.gov.ma).',
        'Guide : https://legantis.net/logiciels/syndic/choisir-logiciel-syndic/',
        'Legantis édite un logiciel de syndic, Legantis Syndic. La grille ne note aucun logiciel d\'avance, le nôtre compris.'])
    p = wb.create_sheet('Copropriété')
    for col, l in zip('ABC', (48, 34, 74)): p.column_dimensions[col].width = l
    p['A1'] = 'Votre copropriété'; p['A1'].font = TITRE
    for i, (lib, val, fmt, aide) in enumerate([
            ('Copropriété', None, None, 'Facultatif'),
            ('Nombre de lots', None, '#,##0', 'Plusieurs éditeurs fixent leur prix d\'après ce nombre'),
            ('Recettes de l\'exercice', None, MAD, 'Contributions appelées et autres produits du syndicat sur l\'année'),
            ('Logiciel 1', 'Logiciel 1', None, 'Remplacez par le nom du logiciel'),
            ('Logiciel 2', 'Logiciel 2', None, ''),
            ('Logiciel 3', 'Logiciel 3', None, '')], start=3):
        p.cell(row=i, column=1, value=lib).font = NORMAL; case(p, f'B{i}', val, saisie=True, fmt=fmt); p.cell(row=i, column=3, value=aide).font = NOTE
    p['A11'] = 'Seuils du décret n° 2.23.700 (à relire si le texte change)'; p['A11'].font = Font(name='Arial', size=10, color=ENCRE, bold=True)
    for i, (lib, val, aide) in enumerate([
            ('États les plus simples : recettes jusqu\'à', 200000, 'Article premier du décret'),
            ('États complets : recettes à partir de', 500000, 'Article premier du décret'),
            ('Rapport d\'un professionnel : recettes au-delà de', 1000000, 'Annexe 1, article 12')], start=12):
        p.cell(row=i, column=1, value=lib).font = NORMAL; case(p, f'B{i}', val, saisie=True, fmt=MAD); p.cell(row=i, column=3, value=aide).font = NOTE
    for i, (lib, f) in enumerate([
            ('États de fin d\'exercice', '=IF(NOT(ISNUMBER(B5)),"Recettes à saisir",IF(B5>=B13,"Annexes 3 à 10",IF(B5>B12,"Annexes 10, 11 et 12 au moins","Annexes 10, 13-1 et 13-2 au moins")))'),
            ('Rapport d\'un professionnel sur les comptes', '=IF(NOT(ISNUMBER(B5)),"Recettes à saisir",IF(B5>B14,"Oui","Non demandé à ce niveau"))')], start=16):
        p.cell(row=i, column=1, value=lib).font = Font(name='Arial', size=10, color=ENCRE, bold=True); case(p, f'B{i}', f)
    l = wb.create_sheet('Grille')
    l['A1'] = 'Vingt critères à vérifier en démonstration'; l['A1'].font = TITRE
    l['A2'] = 'Importance : 3 indispensable, 2 important, 1 utile, 0 ne compte pas. Note : 2 vu et satisfaisant, 1 en partie, 0 absent ou seulement promis.'; l['A2'].font = NOTE
    entete(l, 4, ['Thème', 'Critère', 'L\'essai à faire', 'Importance', 1, 2, 3, 'Remarques'], [20, 34, 66, 12, 15, 15, 15, 36])
    for col, src in zip('EFG', (6, 7, 8)): l[f'{col}4'] = f'=Copropriété!B{src}'
    haut = Alignment(wrap_text=True, vertical='top')
    for r in range(5, 30):
        th, cr, es, im = CRITERES_SYNDIC[r - 5] if r - 5 < len(CRITERES_SYNDIC) else (None, None, None, None)
        for col, v in zip('ABC', (th, cr, es)): case(l, f'{col}{r}', v, saisie=th is None).alignment = haut
        for col, v in zip('DEFGH', (im, None, None, None, None)): case(l, f'{col}{r}', v, saisie=True).alignment = Alignment(wrap_text=True, vertical='top', horizontal=None if col == 'H' else 'center')
        l.row_dimensions[r].height = 28
    dv = DataValidation(type='list', formula1='"0,1,2,3"', allow_blank=True, showErrorMessage=True, errorTitle='Importance', error='0, 1, 2 ou 3'); l.add_data_validation(dv); dv.add('D5:D29')
    dv = DataValidation(type='list', formula1='"0,1,2"', allow_blank=True, showErrorMessage=True, errorTitle='Note', error='0, 1 ou 2'); l.add_data_validation(dv); dv.add('E5:G29')
    l.conditional_formatting.add('E5:G29', FormulaRule(formula=['AND($D5=3,ISNUMBER(E5),E5=0)'], fill=ROUGE))
    l.freeze_panes = 'C5'
    s = wb.create_sheet('Résultat')
    s['A1'] = 'Résultat'; s['A1'].font = TITRE
    entete(s, 3, ['', 1, 2, 3], [44, 30, 30, 30])
    for i, lib in enumerate(('Critères qui comptent', 'Critères notés', 'Indispensables notés 0', 'Résultat pondéré', 'À retenir'), start=4): s.cell(row=i, column=1, value=lib).font = NORMAL
    for col, src, n in zip('BCD', (6, 7, 8), 'EFG'):
        s[f'{col}3'] = f'=Copropriété!B{src}'
        N, D = f'Grille!{n}$5:{n}$29', 'Grille!$D$5:$D$29'
        case(s, f'{col}4', f'=COUNTIF({D},">0")')
        case(s, f'{col}5', f'=COUNTIFS({D},">0",{N},">=0")')
        case(s, f'{col}6', f'=COUNTIFS({D},3,{N},0)')
        case(s, f'{col}7', f'=IF(OR({col}4=0,{col}5<{col}4),"",SUMPRODUCT({D},{N})/(2*SUM({D})))', fmt='0%')
        case(s, f'{col}8', f'=IF({col}5=0,"Pas encore noté",IF({col}6>0,"Un point indispensable manque",IF({col}5<{col}4,"Notation à terminer","Tous les indispensables sont vus")))').alignment = Alignment(wrap_text=True, vertical='top')
    s.conditional_formatting.add('B8:D8', FormulaRule(formula=['B$6>0'], fill=ROUGE)); s.row_dimensions[8].height = 30
    s['A10'] = 'Le pourcentage classe des réponses, pas des éditeurs. Deux résultats proches se départagent sur le contrat, l\'export des données et l\'accueil que vous avez reçu.'; s['A10'].font = NOTE
    for f in wb.worksheets: f.page_setup.orientation = 'landscape'; f.page_setup.paperSize = 9; f.page_setup.fitToWidth = 1; f.page_setup.fitToHeight = 0; f.sheet_properties.pageSetUpPr.fitToPage = True
    l.page_setup.fitToHeight = 1   # vingt-cinq lignes : une seule feuille à emporter en démonstration
    wb.properties.creator = 'Legantis'; wb.properties.lastModifiedBy = 'Legantis'
    wb.save(chemin)


# ── Auto : plan de passage du cahier au logiciel (01/01/2027) ─────────────────────────────────────────────────────────────────────
ETAPES_GARAGE = [   # (étape, à faire, acquis quand, peut rester sur papier, durée proposée en semaines, trois questions du départ)
    ('Préparer', 'Choisir l\'appareil de l\'accueil, la personne qui saisit et celle qui la remplace. Écrire les tarifs courants.', 'Deux personnes savent ouvrir une fiche.', 'La liste des tarifs affichée', 1,
     ('Un appareil et une connexion sont disponibles à l\'accueil.', 'Deux personnes au moins savent enregistrer une voiture.', 'Les tarifs courants (heure, vidange, freins) sont écrits.')),
    ('Enregistrer les voitures qui entrent', 'Client, téléphone, plaque, kilométrage à chaque entrée. Ne pas recopier l\'ancien cahier.', 'Une semaine passe sans voiture oubliée.', 'L\'ancien cahier, pour consultation', 2,
     ('Chaque voiture qui entre est notée le jour même.', 'Le kilométrage d\'entrée est toujours relevé.', 'Une voiture se retrouve par sa plaque, sans tourner les pages.')),
    ('Écrire l\'ordre et l\'accord', 'Lignes de travaux et total, puis réponse du client avec sa date et son moyen.', 'Aucun démontage ne commence sans accord noté.', 'L\'exemplaire signé par le client', 2,
     ('Chaque réparation a un ordre écrit avant de commencer.', 'Le client connaît le total avant le démontage.', 'Son accord est daté, avec le moyen (signature, message, appel).')),
    ('Noter les suppléments', 'Les écrire au moment où on les trouve, acceptés ou refusés, avec leur prix.', 'Le total payé s\'explique ligne par ligne.', 'La fiche imprimée du mécanicien', 1,
     ('Un travail en plus est noté avant d\'être fait.', 'Le client donne son accord pour chaque supplément.', 'Les suppléments refusés restent écrits.')),
    ('Fermer le dossier à la remise des clés', 'Kilométrage de sortie, garantie écrite, prochaine révision.', 'La plaque suffit à retrouver ce qui a été fait.', 'La facture, si elle est établie ailleurs', 1,
     ('Le kilométrage de sortie est relevé.', 'La garantie donnée est écrite, avec sa durée.', 'La prochaine révision est notée (date ou kilométrage).')),
    ('Passer les rendez-vous', 'Un seul agenda pour toute l\'équipe, avec les ponts et les absences.', 'Il ne reste qu\'un agenda.', 'Rien : deux agendas se contredisent', 2,
     ('Il existe un seul agenda pour tout l\'atelier.', 'Chaque pont ou poste a son occupation du jour.', 'Les absences de l\'équipe y figurent.')),
]


def plan_garage(chemin):
    wb = Workbook()
    mode_emploi(wb, 'Passer du cahier au logiciel dans un garage', [
        '1. Feuille « Départ » : répondez Oui ou Non aux dix-huit questions, telles que l\'atelier travaille aujourd\'hui. Le classeur indique la première étape qui n\'est pas acquise : commencez par elle.',
        '2. Feuille « Plan » : écrivez votre jour de départ, un responsable par étape, et réglez les durées. Les dates se calculent. Imprimez la page et affichez-la.',
        '3. Quand une étape est devenue une habitude, écrivez la date dans « Acquise le ». La colonne État suit : à venir, en cours, en retard, acquise.',
        '4. Feuille « Dix voitures » : pendant quelques jours, tenez le cahier et le logiciel ensemble. Recopiez ici le kilométrage, le total et le nombre de suppléments des deux côtés. Les écarts ressortent.',
        '5. Quand dix voitures sont saisies sans écart, fermez le cahier et rangez-le.',
        'Les durées proposées (1 à 2 semaines par étape) viennent de Legantis : ce ne sont pas des règles. Réglez-les selon votre équipe.',
        'Ce plan convient à tout logiciel de garage. N\'y écrivez pas le nom de vos clients : la plaque suffit pour comparer.',
    ], ['Données des clients : loi n° 09-08 et délibération de la CNDP n° 32-2015 du 13/02/2015 sur la gestion des clients (cndp.ma, consultées le 01/01/2027).',
        'Guide : https://legantis.net/logiciels/auto/digitaliser-garage-maroc/'])
    haut, centre = Alignment(wrap_text=True, vertical='top'), Alignment(wrap_text=True, vertical='top', horizontal='center')
    fort = Font(name='Arial', size=10, color=ENCRE, bold=True)
    # Départ : trois questions par étape (lignes 5 à 22), bilan par étape à droite (G5:H10), conclusion en tête.
    d = wb.create_sheet('Départ')
    d['A1'] = 'Où en est votre atelier ?'; d['A1'].font = TITRE
    d['A2'] = 'Commencez par :'; d['A2'].font = fort
    entete(d, 4, ['Étape', 'Aujourd\'hui, dans l\'atelier', 'Oui / Non'], [34, 62, 12])
    for i, et in enumerate(ETAPES_GARAGE):
        for j, question in enumerate(et[5]):
            r = 5 + 3 * i + j
            case(d, f'A{r}', f'{i + 1}. {et[0]}' if j == 0 else None).alignment = haut
            case(d, f'B{r}', question).alignment = haut; case(d, f'C{r}', None, saisie=True).alignment = centre
            d.row_dimensions[r].height = 20
    dv = DataValidation(type='list', formula1='"Oui,Non"', allow_blank=True, showErrorMessage=True, errorTitle='Réponse', error='Oui ou Non'); d.add_data_validation(dv); dv.add('C5:C22')
    d.column_dimensions['D'].width = 3
    for col, t, l in (('E', 'Étape', 40), ('F', 'Oui', 8), ('G', 'Bilan', 20)):
        c = d[f'{col}4']; c.value = t; c.font, c.fill, c.border = ENTETE, FOND_ENTETE, CADRE; d.column_dimensions[col].width = l
    for i, et in enumerate(ETAPES_GARAGE):
        r, z = 5 + i, f'C{5 + 3 * i}:C{7 + 3 * i}'
        case(d, f'E{r}', f'{i + 1}. {et[0]}'); case(d, f'F{r}', f'=COUNTIF({z},"Oui")', fmt='0').alignment = centre
        case(d, f'G{r}', f'=IF(COUNTIF({z},"Oui")+COUNTIF({z},"Non")<3,"À répondre",IF(F{r}=3,"Acquise","À mettre en place"))')
    case(d, 'B2', '=IF(COUNTIF(G5:G10,"À répondre")>0,"Répondez aux "&(18-COUNTIF(C5:C22,"Oui")-COUNTIF(C5:C22,"Non"))&" questions restantes",IF(COUNTIF(G5:G10,"Acquise")=6,"Les six étapes sont acquises",INDEX(E5:E10,MATCH("À mettre en place",G5:G10,0))))', gras=True)
    d.conditional_formatting.add('G5:G10', FormulaRule(formula=['G5="À mettre en place"'], fill=ROUGE))
    # Plan : dates en chaîne depuis le jour de départ (B3) ; une étape commence le lendemain de la fin de la précédente. B4 = date du jour, remplaçable.
    p = wb.create_sheet('Plan')
    p['A1'] = 'Plan de passage au logiciel'; p['A1'].font = TITRE
    for r, lib, v, saisie, aide in ((3, 'Jour de départ', None, True, 'Évitez une semaine de fête ou de départs en vacances.'), (4, 'Date du jour', '=TODAY()', False, 'Calculée à l\'ouverture du classeur.')):
        p[f'A{r}'] = lib; p[f'A{r}'].font = fort; case(p, f'B{r}', v, saisie=saisie, fmt=DATE).alignment = Alignment(horizontal='left'); p[f'C{r}'] = aide; p[f'C{r}'].font = NOTE
    entete(p, 6, ['Étape', 'À faire', 'C\'est acquis quand', 'Peut rester sur papier', 'Responsable', 'Semaines', 'Du', 'Au', 'Acquise le', 'État'], [26, 42, 30, 26, 18, 10, 12, 12, 12, 13])
    for i, et in enumerate(ETAPES_GARAGE):
        r = 7 + i
        for col, v in zip('ABCD', (f'{i + 1}. {et[0]}', et[1], et[2], et[3])): case(p, f'{col}{r}', v, gras=col == 'A').alignment = haut
        case(p, f'E{r}', None, saisie=True).alignment = haut; case(p, f'F{r}', et[4], saisie=True, fmt='0').alignment = centre
        case(p, f'G{r}', '=IF(ISNUMBER(B3),B3,"")' if i == 0 else f'=IF(ISNUMBER(H{r - 1}),H{r - 1}+1,"")', fmt=DATE).alignment = centre
        case(p, f'H{r}', f'=IF(AND(ISNUMBER(G{r}),N(F{r})>0),G{r}+7*F{r}-1,"")', fmt=DATE).alignment = centre
        case(p, f'I{r}', None, saisie=True, fmt=DATE).alignment = centre
        case(p, f'J{r}', f'=IF(ISNUMBER(I{r}),"Acquise",IF(NOT(ISNUMBER(H{r})),"À dater",IF($B$4>H{r},"En retard",IF($B$4>=G{r},"En cours","À venir"))))').alignment = centre
        p.row_dimensions[r].height = 56
    dv = DataValidation(type='whole', operator='between', formula1='1', formula2='26', allow_blank=True, showErrorMessage=True, errorTitle='Semaines', error='Un nombre entier de semaines, de 1 à 26'); p.add_data_validation(dv); dv.add('F7:F12')
    p.conditional_formatting.add('J7:J12', FormulaRule(formula=['J7="En retard"'], fill=ROUGE))
    p['A14'] = 'Étapes acquises'; p['A14'].font = fort; case(p, 'B14', '=COUNTIF(J7:J12,"Acquise")&" sur 6"', gras=True)
    # Dix voitures : deux saisies côte à côte ; une ligne n'est comparée que si ses six valeurs sont des nombres.
    v = wb.create_sheet('Dix voitures')
    v['A1'] = 'Dix voitures, deux saisies'; v['A1'].font = TITRE
    v['A2'] = 'À retenir :'; v['A2'].font = fort; v.merge_cells('B2:F2')
    entete(v, 4, ['Plaque', 'Km, cahier', 'Km, logiciel', 'Total, cahier', 'Total, logiciel', 'Suppléments, cahier', 'Suppléments, logiciel', 'Résultat', 'Ce qui explique l\'écart'], [16, 13, 13, 16, 16, 14, 14, 30, 44])
    for r in range(5, 15):
        case(v, f'A{r}', None, saisie=True)
        for col, fmt in zip('BCDEFG', ('#,##0', '#,##0', MAD, MAD, '0', '0')): case(v, f'{col}{r}', None, saisie=True, fmt=fmt)
        case(v, f'H{r}', f'=IF(COUNTA(A{r}:G{r})=0,"",IF(COUNT(B{r}:G{r})<6,"À compléter",IF(AND(B{r}=C{r},ROUND(D{r}-E{r},2)=0,F{r}=G{r}),"Identique","Écart : "&MID(IF(B{r}<>C{r},", km","")&IF(ROUND(D{r}-E{r},2)<>0,", total","")&IF(F{r}<>G{r},", suppléments",""),3,40))))')
        case(v, f'I{r}', None, saisie=True).alignment = haut; v.row_dimensions[r].height = 24
    case(v, 'B2', '=IF(COUNTIF(H5:H14,"Identique")=10,"Dix voitures sans écart : vous pouvez fermer le cahier",COUNTIF(H5:H14,"Identique")&" sur 10 sans écart, "&COUNTIF(H5:H14,"Écart*")&" avec écart : continuez les deux saisies")', gras=True)
    v.conditional_formatting.add('H5:H14', FormulaRule(formula=['LEFT(H5,5)="Écart"'], fill=ROUGE))
    for f in wb.worksheets: f.page_setup.orientation = 'landscape'; f.page_setup.paperSize = 9; f.page_setup.fitToWidth = 1; f.page_setup.fitToHeight = 1; f.sheet_properties.pageSetUpPr.fitToPage = True
    wb.properties.creator = 'Legantis'; wb.properties.lastModifiedBy = 'Legantis'
    wb.save(chemin)


MODELES = {
    ('logiciels', 'syndic', 'repartition-charges-copropriete', 'modele-repartition-charges-copropriete.xlsx'): syndic,
    ('logiciels', 'syndic', 'choisir-logiciel-syndic', 'grille-choix-logiciel-syndic.xlsx'): choix_syndic,
    ('logiciels', 'immobilier', 'quittance-de-loyer-maroc', 'modele-suivi-loyers-quittance.xlsx'): immobilier,
    ('logiciels', 'rh', 'gestion-des-conges-maroc', 'modele-suivi-conges.xlsx'): rh,
    ('logiciels', 'auto', 'ordre-de-reparation-garage', 'modele-ordre-de-reparation.xlsx'): auto,
    ('logiciels', 'auto', 'digitaliser-garage-maroc', 'plan-passage-au-logiciel-garage.xlsx'): plan_garage,
    ('logiciels', 'intervention', 'bon-d-intervention', 'modele-bon-d-intervention.xlsx'): intervention,
    ('logiciels', 'btp', 'attachement-de-travaux-maroc', 'modele-attachement-de-travaux.xlsx'): btp,
}
if __name__ == '__main__':
    for parties, fabrique in MODELES.items():
        chemin = os.path.join(SITE, *parties)
        os.makedirs(os.path.dirname(chemin), exist_ok=True)
        fabrique(chemin)
        print('écrit', os.path.relpath(chemin, SITE))
