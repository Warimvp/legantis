"""Vérifie les formules des cinq modèles Excel : copie, saisies connues, recalcul par LibreOffice (soffice --headless), relecture
des valeurs calculées, et aucune cellule en erreur (#NAME?, #VALUE!, Err:…) dans aucune feuille.
    ~/.local/bin/uv run --no-project --with openpyxl python outils/test_modeles_xlsx.py
Sortie 1 au premier écart. Sabotage : SABOTAGE=1 casse une formule de chaque copie ; le test doit alors échouer."""
import datetime, glob, os, shutil, subprocess, sys, tempfile
from openpyxl import load_workbook

RAC = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
SITE = os.path.join(RAC, 'site', 'logiciels')
SABOTAGE = os.environ.get('SABOTAGE') == '1'
echecs, n = [], 0


def recalcule(src, saisies):
    tmp = tempfile.mkdtemp(); entree = os.path.join(tmp, 'entree.xlsx'); shutil.copy(src, entree)
    wb = load_workbook(entree)
    for (feuille, ref), val in saisies.items(): wb[feuille][ref] = val
    wb.save(entree)
    sortie = os.path.join(tmp, 'sortie'); os.makedirs(sortie)
    profil = 'file://' + os.path.join(tmp, 'profil')   # profil jetable : ne touche pas au LibreOffice du poste
    for essai in range(3):   # LibreOffice se fige parfois au démarrage (observé le 13/12/2026) : on l'arrête et on recommence
        try:
            subprocess.run(['soffice', f'-env:UserInstallation={profil}{essai}', '--headless', '--calc', '--convert-to', 'xlsx', '--outdir', sortie, entree], capture_output=True, timeout=90); break
        except subprocess.TimeoutExpired:
            subprocess.run(['pkill', '-f', f'UserInstallation={profil}{essai}'])
    res = os.path.join(sortie, 'entree.xlsx')
    if not os.path.exists(res): echecs.append(f'{os.path.basename(src)} : LibreOffice n\'a pas produit de fichier'); return None
    return load_workbook(res, data_only=True)


def egal(nom, obtenu, attendu):
    global n; n += 1
    ok = (abs(obtenu - attendu) < 0.005) if isinstance(attendu, (int, float)) and isinstance(obtenu, (int, float)) else obtenu == attendu
    if not ok: echecs.append(f'{nom} : obtenu {obtenu!r}, attendu {attendu!r}')


def sans_erreur(nom, wb):
    for ws in wb.worksheets:
        for ligne in ws.iter_rows():
            for c in ligne:
                if isinstance(c.value, str) and (c.value.startswith('#') or c.value.startswith('Err:')): echecs.append(f'{nom} {ws.title}!{c.coordinate} : {c.value}'); return


# Syndic : 8 lots, total 1 000, budget 120 000 + réserve 8 000, 4 appels ; lot A1 = 95 tantièmes.
f = os.path.join(SITE, 'syndic', 'repartition-charges-copropriete', 'modele-repartition-charges-copropriete.xlsx')
s = {('Paramètres', 'B6'): 8000, ('Encaissements', 'C2'): 2}
if SABOTAGE: s[('Lots', 'E5')] = '=ROUND(Paramètres!$B$10*C5/1100,2)'
wb = recalcule(f, s)
if wb:
    sans_erreur('syndic', wb)
    egal('syndic total à appeler', wb['Paramètres']['B10'].value, 128000)
    egal('syndic somme des quotes-parts', wb['Paramètres']['B11'].value, 1000)
    egal('syndic contrôle', wb['Paramètres']['B12'].value, 'OK')
    egal('syndic part du lot A1', wb['Lots']['E5'].value, 12160)          # 128 000 × 95 / 1 000
    egal('syndic appel du lot A1', wb['Lots']['F5'].value, 3040)          # 12 160 / 4
    egal('syndic part du lot B4', wb['Lots']['E12'].value, 25600)         # 128 000 × 200 / 1 000
    egal('syndic écart d\'arrondi', wb['Paramètres']['B14'].value, 0)
    egal('syndic appelé A1 après 2 appels', wb['Encaissements']['B5'].value, 6080)
    egal('syndic solde A1', wb['Encaissements']['H5'].value, 6080 - 2850)
    egal('syndic statut A1', wb['Encaissements']['I5'].value, 'À relancer')
    egal('syndic ligne vide', wb['Encaissements']['A40'].value, None)
# Contrôle des quotes-parts : une quote-part fausse doit faire apparaître l'écart.
wb = recalcule(f, {('Lots', 'C12'): 210})
if wb: egal('syndic écart de quote-part détecté', wb['Paramètres']['B12'].value, 'ÉCART de 10 : corrigez la feuille Lots')

# Immobilier : L1 = 4 000 + 300 ; janvier payé, février 2 000 + 300 ; L2 depuis mars.
f = os.path.join(SITE, 'immobilier', 'quittance-de-loyer-maroc', 'modele-suivi-loyers-quittance.xlsx')
s = {}
if SABOTAGE: s[('Quittance', 'B11')] = '=SUMIFS(Paiements!$E$5:$E$504,Paiements!$B$5:$B$504,$B$2,Paiements!$C$5:$C$504,$B$3)'
wb = recalcule(f, s)
if wb:
    sans_erreur('immobilier', wb)
    q = wb['Quittance']
    egal('quittance titre (janvier payé)', q['A16'].value, 'QUITTANCE DE LOYER')
    egal('quittance loyer payé', q['B11'].value, 4000)
    egal('quittance charges payées', q['B12'].value, 300)
    egal('quittance total', q['B13'].value, 4300)
    egal('quittance date du paiement', q['B14'].value, datetime.datetime(2026, 1, 3))
    egal('quittance texte', '4 300,00' in (q['A18'].value or '').replace(' ', ' ').replace('\xa0', ' ') or '4,300.00' in (q['A18'].value or ''), True)
    sv = wb['Suivi']
    egal('suivi L1 janvier', sv['B5'].value, 0)
    egal('suivi L1 février', sv['C5'].value, 2000)
    egal('suivi L1 mars (rien payé)', sv['D5'].value, 4300)
    egal('suivi L2 février (avant le bail)', sv['C6'].value, None)
    egal('suivi L2 mars', sv['D6'].value, 0)
wb = recalcule(f, {('Quittance', 'B3'): datetime.date(2026, 2, 1)})
if wb:
    egal('reçu partiel (février)', wb['Quittance']['A16'].value, 'REÇU DE PAIEMENT PARTIEL')
    egal('reste à payer (février)', '2 000,00' in (wb['Quittance']['A23'].value or '').replace(' ', ' ').replace('\xa0', ' ') or '2,000.00' in (wb['Quittance']['A23'].value or ''), True)
wb = recalcule(f, {('Quittance', 'B3'): datetime.date(2026, 5, 1)})
if wb: egal('aucun paiement (mai)', wb['Quittance']['A16'].value, 'AUCUN PAIEMENT ENREGISTRÉ')

# RH : 1,5 jour par mois saisi pour le test ; période 2026, calcul au 01/07/2026 ; repos le dimanche ; 08/04/2026 férié (fictif, pour le test).
f = os.path.join(SITE, 'rh', 'gestion-des-conges-maroc', 'modele-suivi-conges.xlsx')
wb = recalcule(f, {})
if wb:
    sans_erreur('rh (vide)', wb)
    egal('rh rappel de saisie', wb['Paramètres']['A12'].value, 'À FAIRE : saisissez le nombre de jours acquis par mois de service (case B7).')
    egal('rh acquis sans paramètre', wb['Salariés']['F5'].value, 0)
s = {('Paramètres', 'B7'): 1.5, ('Paramètres', 'D3'): datetime.date(2026, 4, 8)}
if SABOTAGE: s[('Salariés', 'G5')] = '=SUMIFS(Congés!$E$5:$E$504,Congés!$A$5:$A$504,A5)'
wb = recalcule(f, s)
if wb:
    sans_erreur('rh', wb)
    sa, co = wb['Salariés'], wb['Congés']
    egal('rh mois de service salarié 1', sa['D5'].value, 6)               # 01/01 → 01/07/2026
    egal('rh acquis salarié 1', sa['F5'].value, 9)                        # 6 × 1,5
    egal('rh jours du 06 au 11/04 (dimanche repos, 08/04 férié)', co['E5'].value, 5)
    egal('rh pris validés salarié 1', sa['G5'].value, 5)
    egal('rh demandes en attente salarié 1', sa['H5'].value, 6)           # 03 → 08/08/2026, lundi → samedi
    egal('rh solde salarié 1', sa['I5'].value, 4 + 9 - 5)
    egal('rh mois salarié 2 (entré le 15/04)', sa['D6'].value, 2)          # 15/04 → 01/07 = 2 mois complets
    egal('rh autre absence non décomptée', sa['G6'].value, 0)
wb = recalcule(f, {('Paramètres', 'B7'): 1.5, ('Paramètres', 'B8'): 'Samedi et dimanche'})
if wb: egal('rh repos samedi et dimanche : 06 au 11/04', wb['Congés']['E5'].value, 5)

# Auto : 1,5 h et 0,5 h à 200, pièces 350 et 400, supplément accepté 2 × 300, refusé 120 ; TVA 20 % saisie pour le test.
f = os.path.join(SITE, 'auto', 'ordre-de-reparation-garage', 'modele-ordre-de-reparation.xlsx')
wb = recalcule(f, {})
if wb:
    sans_erreur('auto (taux vide)', wb)
    egal('auto rappel du taux', wb['Garage']['A10'].value, 'À FAIRE : saisissez votre taux de TVA (case B7), 0 si vous n\'en facturez pas.')
    egal('auto TTC sans taux', wb['Ordre']['E42'].value, 'Taux à saisir')
s = {('Garage', 'B7'): 0.2, ('Ordre', 'E50'): 84000}
if SABOTAGE: s[('Ordre', 'E39')] = '=SUM(E30:E35)'
wb = recalcule(f, s)
if wb:
    sans_erreur('auto', wb)
    o, t = wb['Ordre'], wb['Registre']
    egal('auto main-d\'œuvre', o['E37'].value, 400)
    egal('auto pièces', o['E38'].value, 750)
    egal('auto suppléments acceptés seulement', o['E39'].value, 600)
    egal('auto total HT', o['E40'].value, 1750)
    egal('auto TVA', o['E41'].value, 350)
    egal('auto TTC', o['E42'].value, 2100)
    egal('auto km de sortie incohérent', (o['A53'].value or '').startswith('À VÉRIFIER'), True)
    egal('auto aucune alerte de supplément', o['A43'].value or '', '')
    egal('registre en retard', t['J5'].value, 'En retard')
    egal('registre en cours', t['J6'].value, 'En cours')
    egal('registre rendu', t['J7'].value, 'Rendu')
    egal('registre ligne vide', t['J8'].value or '', '')
wb = recalcule(f, {('Garage', 'B7'): 0, ('Ordre', 'A31'): 'En attente'})
if wb:
    egal('auto TTC à taux zéro', wb['Ordre']['E42'].value, 1750)
    egal('auto supplément en attente signalé', wb['Ordre']['A43'].value, 'À FAIRE : un supplément attend la réponse du client.')

# Intervention : 09:00–11:45 moins 15 min = 2,5 h à 200, déplacement 100, filtres 2 × 75, joint 40 non facturé ; puis une nuit 22:30–01:00.
f = os.path.join(SITE, 'intervention', 'bon-d-intervention', 'modele-bon-d-intervention.xlsx')
wb = recalcule(f, {})
if wb:
    sans_erreur('intervention (taux vide)', wb)
    egal('intervention rappel du taux', (wb['Entreprise']['A10'].value or '').startswith('À FAIRE'), True)
    egal('intervention TTC sans taux', wb['Bon']['E37'].value, 'Taux à saisir')
s = {('Entreprise', 'B7'): 0.2, ('Bon', 'C15'): datetime.time(22, 30), ('Bon', 'D15'): datetime.time(1, 0), ('Bon', 'B44'): 'Carte électronique'}
if SABOTAGE: s[('Bon', 'E35')] = '=SUM(E27:E34)'; s[('Bon', 'F15')] = '=ROUND((D15-C15)*24,2)'
wb = recalcule(f, s)
if wb:
    sans_erreur('intervention', wb)
    o, t, p = wb['Bon'], wb['Registre'], wb['Préventif']
    egal('intervention durée moins la pause', o['F14'].value, 2.5)
    egal('intervention durée après minuit', o['F15'].value, 2.5)
    egal('intervention main-d\'œuvre', o['E27'].value, 1000)
    egal('intervention total à facturer HT', o['E35'].value, 1250)
    egal('intervention TVA', o['E36'].value, 250)
    egal('intervention TTC', o['E37'].value, 1500)
    egal('intervention aucune alerte de ligne', o['A38'].value or '', '')
    egal('intervention matériel sans date', (o['A46'].value or '').startswith('À FAIRE'), True)
    for r, e in ((5, 'Terminé'), (6, 'À faire signer'), (7, 'En retard'), (8, 'Planifié'), (9, 'À planifier'), (10, '')): egal(f'intervention registre ligne {r}', t[f'J{r}'].value or '', e)
    egal('préventif prochaine visite', str(p['F5'].value)[:10], '2027-01-10')
    for r, e in ((5, 'En retard'), (6, 'Dans les 30 jours'), (7, 'À jour'), (8, '')): egal(f'préventif ligne {r}', p[f'G{r}'].value or '', e)
wb = recalcule(f, {('Entreprise', 'B7'): 0, ('Bon', 'E14'): 300, ('Bon', 'A28'): None, ('Bon', 'B44'): 'Carte', ('Bon', 'B45'): datetime.date(2027, 1, 12), ('Bon', 'E45'): datetime.date(2027, 1, 10)})
if wb:
    egal('intervention pause trop longue', (wb['Bon']['A38'].value or '').startswith('À VÉRIFIER'), True)
    egal('intervention retour avant enlèvement', (wb['Bon']['A46'].value or '').startswith('À VÉRIFIER'), True)
wb = recalcule(f, {('Entreprise', 'B7'): 0, ('Bon', 'A28'): ''})
if wb:
    egal('intervention TTC à taux zéro', wb['Bon']['E37'].value, 650)
    egal('intervention ligne sans choix signalée', (wb['Bon']['A38'].value or '').startswith('À FAIRE'), True)

# BTP : 1.1 = 2 × 12 × 0,6 × 1 = 14,4 ; 1.10 = 6 × 1,2 × 1,2 × 0,4 = 3,456 (ne doit pas se confondre avec 1.1) ; 2.1 = 36 − 3,6 = 32,4. Remis le 01/02, réponse à 30 jours.
f = os.path.join(SITE, 'btp', 'attachement-de-travaux-maroc', 'modele-attachement-de-travaux.xlsx')
J = datetime.date
def etat(wb): return wb['Marché']['B23'].value
def alerte_btp(wb): return (wb['Attachement']['A30'].value or '')
s = {('Marché', 'B12'): J(2027, 3, 3)}
if SABOTAGE: s[('Attachement', 'G7')] = '=SUMPRODUCT((LEFT(Métré!$B$5:$B$304,3)=A7)*1,Métré!$H$5:$H$304)'; s[('Marché', 'B21')] = '=B16+15'
wb = recalcule(f, s)
if wb:
    sans_erreur('btp (taux vide)', wb); a = wb['Attachement']
    for ref, v in (('G7', 14.4), ('G8', 1.44), ('G9', 3.456), ('G10', 32.4), ('H7', 104.4), ('H9', 15.456), ('J27', 11944.80), ('K27', 44344.80), ('J28', 'Taux à saisir'), ('J29', 'Taux à saisir')): egal(f'btp {ref}', a[ref].value, v)
    egal('btp pourcentage', round(a['I7'].value, 4), 0.87)
    egal('btp aucune alerte', alerte_btp(wb), '')
    egal('btp rappel du taux', (wb['Marché']['A25'].value or '').startswith('À FAIRE'), True)
    egal('btp date limite du maître d\'ouvrage', str(wb['Marché']['B21'].value)[:10], '2027-03-03')
    egal('btp dernier jour du délai', etat(wb), 'En attente de réponse')
wb = recalcule(f, {('Marché', 'B10'): 0.2, ('Marché', 'B12'): J(2027, 3, 4), ('Métré', 'J7'): None, ('Métré', 'J5'): ''})
if wb:
    sans_erreur('btp', wb)
    egal('btp TVA', wb['Attachement']['J28'].value, 2388.96); egal('btp TTC du mois', wb['Attachement']['J29'].value, 14333.76); egal('btp TTC cumulé', wb['Attachement']['K29'].value, 53213.76)
    egal('btp délai du maître d\'ouvrage passé', etat(wb), 'Délai du maître d\'ouvrage passé')
    egal('btp ouvrage caché sans relevé', wb['Métré']['L5'].value, 'Relevé à deux à faire'); egal('btp alerte ouvrage caché', 'ouvrage caché' in alerte_btp(wb), True)
wb = recalcule(f, {('Marché', 'B10'): 0, ('Marché', 'B12'): J(2027, 2, 26), ('Marché', 'B17'): J(2027, 2, 10), ('Marché', 'B18'): 'Oui', ('Attachement', 'F10'): 290})
if wb:
    egal('btp TTC à taux zéro', wb['Attachement']['J29'].value, 11944.80)
    egal('btp date limite de l\'entreprise', str(wb['Marché']['B22'].value)[:10], '2027-02-25'); egal('btp délai de l\'entreprise passé', etat(wb), 'Votre délai de réponse est passé')
    egal('btp quantité du marché dépassée', 'dépasse' in alerte_btp(wb), True)
wb = recalcule(f, {('Marché', 'B16'): '', ('Métré', 'B5'): '9.9'})
if wb:
    egal('btp pas encore remis', etat(wb), 'À remettre'); egal('btp prix absent', wb['Métré']['L5'].value, 'Prix absent du bordereau'); egal('btp alerte prix absent', 'absent du bordereau' in alerte_btp(wb), True)
wb = recalcule(f, {('Marché', 'B17'): J(2027, 2, 10), ('Marché', 'B18'): 'Non', ('Attachement', 'A11'): '1.1', ('Attachement', 'B11'): 'Doublon'})
if wb:
    egal('btp accepté', etat(wb), 'Accepté'); egal('btp numéro en double', 'deux fois' in alerte_btp(wb), True)
wb = recalcule(f, {('Marché', 'B17'): J(2027, 2, 10), ('Marché', 'B18'): 'Oui', ('Marché', 'B19'): J(2027, 2, 15)})
if wb: egal('btp réponse envoyée', etat(wb), 'Réponse envoyée')

# Grille « choisir un logiciel de syndic » : importances par défaut = 42 points, donc 84 au plus ; seuils du décret à leurs bornes exactes.
f = os.path.join(SITE, 'syndic', 'choisir-logiciel-syndic', 'grille-choix-logiciel-syndic.xlsx')
wb = recalcule(f, {})
if wb:
    sans_erreur('choix syndic (vide)', wb)
    egal('choix importances', sum(wb['Grille'][f'D{r}'].value or 0 for r in range(5, 30)), 42)
    egal('choix vide', wb['Résultat']['B8'].value, 'Pas encore noté'); egal('choix vide sans pourcentage', wb['Résultat']['B7'].value or '', ''); egal('choix recettes absentes', wb['Copropriété']['B16'].value, 'Recettes à saisir')
s = {('Copropriété', 'B6'): 'Alpha'}
for r in range(5, 25): s[('Grille', f'E{r}')] = 2; s[('Grille', f'F{r}')] = 1; s[('Grille', f'G{r}')] = 2
s[('Grille', 'F5')] = 0; s[('Grille', 'G24')] = None
if SABOTAGE: s[('Résultat', 'C7')] = '=SUM(Grille!F5:F29)/40'; s[('Résultat', 'C6')] = 0
wb = recalcule(f, s)
if wb:
    sans_erreur('choix syndic', wb); q = wb['Résultat']
    egal('choix nom repris', (q['B3'].value, wb['Grille']['E4'].value), ('Alpha', 'Alpha'))
    egal('choix tout vu', q['B7'].value, 1); egal('choix tout vu, conclusion', q['B8'].value, 'Tous les indispensables sont vus')
    egal('choix pondéré', q['C7'].value, 39 / 84); egal('choix indispensable absent', (q['C6'].value, q['C8'].value), (1, 'Un point indispensable manque'))
    egal('choix incomplet', (q['D5'].value, q['D7'].value or '', q['D8'].value), (19, '', 'Notation à terminer'))
s = {('Grille', f'E{r}'): 2 for r in range(5, 25)}; s[('Grille', 'D9')] = 0; s[('Grille', 'E9')] = None; s[('Grille', 'B25')] = 'Critère ajouté'; s[('Grille', 'D25')] = 3; s[('Grille', 'E25')] = 1
wb = recalcule(f, s)
if wb: egal('choix critère écarté et critère ajouté', (wb['Résultat']['B4'].value, wb['Résultat']['B5'].value), (20, 20)); egal('choix pourcentage avec critère ajouté', wb['Résultat']['B7'].value, 81 / 84)
for recettes, etats, rapport in ((200000, 'Annexes 10, 13-1 et 13-2 au moins', 'Non demandé à ce niveau'), (200001, 'Annexes 10, 11 et 12 au moins', 'Non demandé à ce niveau'), (499999, 'Annexes 10, 11 et 12 au moins', 'Non demandé à ce niveau'), (500000, 'Annexes 3 à 10', 'Non demandé à ce niveau'), (1000000, 'Annexes 3 à 10', 'Non demandé à ce niveau'), (1000001, 'Annexes 3 à 10', 'Oui')):
    wb = recalcule(f, {('Copropriété', 'B5'): recettes})
    if wb: egal(f'choix seuil {recettes}', (wb['Copropriété']['B16'].value, wb['Copropriété']['B17'].value), (etats, rapport))

# Plan « digitaliser un garage » : départ (première étape non acquise), dates en chaîne, états à leurs bornes, comparaison des dix voitures.
f = os.path.join(SITE, 'auto', 'digitaliser-garage-maroc', 'plan-passage-au-logiciel-garage.xlsx')
wb = recalcule(f, {})
if wb:
    sans_erreur('garage (vide)', wb)
    egal('garage départ vide', wb['Départ']['B2'].value, 'Répondez aux 18 questions restantes'); egal('garage sans date', (wb['Plan']['G7'].value or '', wb['Plan']['J12'].value), ('', 'À dater')); egal('garage voitures vides', wb['Dix voitures']['B2'].value, '0 sur 10 sans écart, 0 avec écart : continuez les deux saisies')
s = {('Départ', f'C{r}'): 'Oui' for r in range(5, 23)}; s[('Départ', 'C12')] = 'Non'; s[('Départ', 'C20')] = 'Non'
J = datetime.date
s.update({('Plan', 'B3'): J(2027, 2, 1), ('Plan', 'B4'): J(2027, 2, 21), ('Plan', 'I7'): J(2027, 2, 8)})
for r in range(5, 15):
    for col, val in zip('ABCDEFG', (f'{r}-A-1', 1000 * r, 1000 * r, 450.1, 450.1, 1, 1)): s[('Dix voitures', f'{col}{r}')] = val
s[('Dix voitures', 'C6')] = 6001; s[('Dix voitures', 'E7')] = 450.2; s[('Dix voitures', 'G7')] = 0; s[('Dix voitures', 'F8')] = None
if SABOTAGE: s[('Plan', 'H8')] = '=G8+7*F8'; s[('Départ', 'F7')] = '=COUNTIF(C5:C22,"Oui")'; s[('Dix voitures', 'H7')] = '=IF(B7=C7,"Identique","Écart")'
wb = recalcule(f, s)
if wb:
    sans_erreur('garage', wb); d, p, v = wb['Départ'], wb['Plan'], wb['Dix voitures']
    egal('garage première étape à mettre en place', (d['B2'].value, d['F7'].value, d['G5'].value, d['G7'].value, d['G10'].value), ("3. Écrire l'ordre et l'accord", 2, 'Acquise', 'À mettre en place', 'À mettre en place'))
    egal('garage dates', [str(p[c].value)[:10] for c in ('G7', 'H7', 'G8', 'H8', 'G12', 'H12')], ['2027-02-01', '2027-02-07', '2027-02-08', '2027-02-21', '2027-03-22', '2027-04-04'])
    egal('garage états', [p[f'J{r}'].value for r in (7, 8, 9)], ['Acquise', 'En cours', 'À venir']); egal('garage acquises', p['B14'].value, '1 sur 6')
    egal('garage écarts', [v[f'H{r}'].value for r in (5, 6, 7, 8)], ['Identique', 'Écart : km', 'Écart : total, suppléments', 'À compléter']); egal('garage bilan', v['B2'].value, '7 sur 10 sans écart, 2 avec écart : continuez les deux saisies')
s.update({('Plan', 'B4'): J(2027, 2, 22), ('Départ', 'C12'): 'Oui', ('Départ', 'C20'): 'Oui', ('Dix voitures', 'C6'): 6000, ('Dix voitures', 'E7'): 450.1, ('Dix voitures', 'G7'): 1, ('Dix voitures', 'F8'): 1})
wb = recalcule(f, s)
if wb: egal('garage tout acquis, retard au lendemain, cahier fermé', (wb['Départ']['B2'].value, wb['Plan']['J8'].value, wb['Dix voitures']['B2'].value), ('Les six étapes sont acquises', 'En retard', 'Dix voitures sans écart : vous pouvez fermer le cahier'))

print(f'{n} vérifications, {len(echecs)} écart(s)' + (' (SABOTAGE)' if SABOTAGE else ''))
for e in echecs: print('  ✗', e)
sys.exit(1 if echecs else 0)
