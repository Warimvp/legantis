"""Génère les trois modèles Excel gratuits liés aux guides de /logiciels/<fiche>/<guide>/ (13/12/2026).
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


MODELES = {
    ('logiciels', 'syndic', 'repartition-charges-copropriete', 'modele-repartition-charges-copropriete.xlsx'): syndic,
    ('logiciels', 'immobilier', 'quittance-de-loyer-maroc', 'modele-suivi-loyers-quittance.xlsx'): immobilier,
    ('logiciels', 'rh', 'gestion-des-conges-maroc', 'modele-suivi-conges.xlsx'): rh,
}
if __name__ == '__main__':
    for parties, fabrique in MODELES.items():
        chemin = os.path.join(SITE, *parties)
        os.makedirs(os.path.dirname(chemin), exist_ok=True)
        fabrique(chemin)
        print('écrit', os.path.relpath(chemin, SITE))
