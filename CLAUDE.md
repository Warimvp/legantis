# Legantis, site vitrine

Site statique en HTML et CSS, sans étape de construction, de **LEGANTIS DIGITAL SERVICE SAS**. Il est publié sur https://legantis.net par GitHub Pages à chaque push sur `main`. Le dossier `worker/` contient le Worker Cloudflare qui reçoit les formulaires.

**Ce dépôt est public.** Les notes de travail sont dans un fichier privé, importé ci-dessous. S'il existe sur ta machine, lis-le avant d'agir et tiens-le à jour.

@~/Documents/bureaux/Legantis-Acquisition/documents-internes/CLAUDE-legantis-interne.md

## Ce qui ne va jamais dans ce dépôt

Prix ou hypothèses de prix, prospects, stratégie commerciale, état réel des produits, comptes, adresses personnelles, secrets. `outils/controles_site.py` et `outils/avant_production.py` refusent une partie de ces contenus ; le reste dépend de la relecture.

## Structure

- `site/` : les pages publiées, sans aucune étape de construction. `site/assets/site.css` est la feuille unique.
- `site/assets/lumiere.js` : effets à la souris. `site/assets/conversion.js` : formulaires et simulateur. Le site fonctionne sans script.
- `site/realisations/demos/distribution-os/` : démonstration interactive Distribution OS (données fictives, aucune requête), mode d'emploi dans `docs/distribution-os.md`.
- `site/realisations/demos/restaurant/`, `reservation/`, `services/` : démonstrations interactives, entreprises fictives, état en mémoire, aucune requête. Après modification : `node outils/captures_demos.js`.
- `worker/` : Worker des formulaires, tests dans `worker/test/`, mise en service dans `worker/README.md`.
- Avis clients : `/donner-mon-avis/` et `/en/leave-a-review/` (hors index, non reliées), Worker `POST /avis`, publication manuelle : `docs/avis-clients.md`.
- Fiches Legantis Pro : `/logiciels/<application>/` (e-doc, rh, intervention, auto, btp, immobilier, syndic), liste `FICHES_PRO` de `controles_site.py`. Fonctions relevées dans le code de legantis-pro, limites écrites, aucun prix (lien vers `https://pro.legantis.net/tarifs`).
- Guides métier des fiches : `/logiciels/<fiche>/<guide>/` (listes `GUIDES_PRO` et `GUIDES_TOUS` de `controles_site.py`, un guide par intention ; `syndic/choisir-logiciel-syndic/` nomme des concurrents : annonces datées, sans prix ni superlatif, limites de Legantis Syndic écrites, contrôlées ; `auto/digitaliser-garage-maroc/` : par où commencer, limites d'Auto et sources CNDP contrôlées), sources officielles datées, modèle `.xlsx` gratuit à côté de la page, généré par `outils/modeles_xlsx.py` (`~/.local/bin/uv run --no-project --with openpyxl python outils/modeles_xlsx.py`), formules éprouvées par `outils/test_modeles_xlsx.py` (recalcul LibreOffice ; `SABOTAGE=1` doit échouer).
- Guide « cahier des charges » : `/cahier-des-charges-site-web-application/`, trois documents Word (modèle, deux exemples d'entreprises fictives) générés par `outils/modeles_docx.py`, vérifiés par `outils/test_modeles_docx.py` (`SABOTAGE=1` : 12 défauts introduits, tous doivent être vus).
- Legantis Sign : `/legantis-sign/`, logiciel pas encore ouvert. Cinq résultats de laboratoire enregistrés (documents fictifs), recopiés mot pour mot du vérificateur ; ni dépôt de fichier, ni offre, ni prix. `controles_site.py` refuse un agrément, une conformité ou une valeur juridique affirmés, et tout cachet qui ne découle pas de ses huit lignes (sabotages dans `sabotages_controles_sign.py`).
- Étude de cas Joutia : `/etude-de-cas-joutia/`, produit interne, aucun chiffre d'utilisation. `controles_site.py` refuse sur toute page qui nomme Joutia : chiffre d'usage, « protection acheteurs », notifications push, « conçu par Legantis », App Store hors `/ma/` (sabotages dans `sabotages_controles_logiciels.py`).
- Recrutement : `/stage-commercial-casablanca/` (offre de stage balisée `JobPosting`, candidature par e-mail, paragraphe `#candidatures` des mentions légales). Une offre expirée fait échouer `controles_site.py` : retirer la page ou repousser la date.
- `config/commercial.json` : valeurs commerciales de production, appliquées à `site/` par `outils/commercial.py`. Le bloc `pro` porte la grille Legantis Pro recopiée de pro.legantis.net/tarifs (blocs `<!-- commercial:pro-… -->`), seuls montants Pro admis.
- Navigation (barre, menu plein écran, colonne Logiciels du pied, barre d'appel) : écrite dans toutes les pages par `python3 outils/navigation.py` (`--verifier` : 0 page à réécrire). Sur une fiche ou un guide, tout lien d'essai garde `?logiciel=<fiche>` ; `controles_site.py` refuse un lien vers l'accueil du portail.
- `mesure/` : mesure préparée, non activée. `docs/` : modes d'emploi techniques.
- Registre des pages : `config/registre-seo.json` (une ligne par page : langue, type, indexation, traductions) et `config/redirections.json`. Toute page ajoutée, retirée ou passée hors index se déclare là ; le sitemap en est tiré, jamais retouché à la main. Mode d'emploi : `docs/registre-seo.md`.
- `outils/` : contrôles du site.

## Contrôles

Depuis la racine du dépôt :

```bash
python3 outils/controles_site.py
```

```bash
python3 outils/registre_seo.py
```

```bash
node outils/largeurs.js
```

```bash
node outils/parcours_test.mjs
```

```bash
node --test outils/test_distribution_os.js
```

```bash
node outils/parcours_distribution_os.mjs
```

```bash
node outils/test_demo_restaurant.mjs
```

```bash
node outils/test_demo_reservation.mjs
```

La démonstration de réservation sème ses rendez-vous d'après la date : `JOUR_FIGE=2026-11-11T10:00 node outils/test_demo_reservation.mjs` fige l'horloge pour rejouer un jour donné (dimanche, jour férié, un seul créneau libre…).

```bash
node outils/test_demo_services.mjs
```

```bash
node outils/test_cls_assistant.mjs
```

```bash
node outils/test_utm_demos.mjs
```

```bash
node outils/test_formulaires.mjs
```

```bash
node outils/test_contact_rapide.mjs
```

```bash
node outils/test_avis.mjs
```

```bash
python3 outils/sabotages_controles_avis.py
```

```bash
python3 outils/sabotages_controles_stage.py
```

```bash
node outils/test_ordre_deploiement.mjs
```

```bash
python3 outils/sabotages_controles_accueil.py
```

```bash
python3 outils/sabotages_controles_logiciels.py
```

```bash
python3 outils/sabotages_controles_guides.py
```

```bash
python3 outils/sabotages_controles_sign.py
```

```bash
python3 outils/sabotages_controles_garage.py
```

Les prix de Legantis Pro affichés sur le site (`config/commercial.json`, bloc `pro`) doivent être ceux de https://pro.legantis.net/tarifs :

```bash
python3 outils/test_grille_pro.py
```

```bash
~/.local/bin/uv run --no-project --with openpyxl python outils/test_modeles_xlsx.py
```

```bash
SABOTAGE=1 ~/.local/bin/uv run --no-project --with python-docx python outils/test_modeles_docx.py
```

Sur le moteur de Safari : préfixer par `NAVIGATEUR=webkit TOUCHE_TAB=Alt+Tab`.

Depuis `worker/` :

```bash
node --test test/*.test.js
```

```bash
node test/sabotages.mjs
```

Un contrôle qui ne peut pas échouer ne prouve rien : éprouve chaque nouveau critère sur une copie volontairement cassée. Après une modification de contenu, relance `python3 outils/lastmod.py`.

## Publier

Jamais sans l'accord du propriétaire. Un seul commit au-dessus de `origin/main`, contrôlé par :

```bash
python3 outils/avant_production.py --complet
```

Si le Worker change, déploie-le d'abord avec `npx wrangler@4 deploy` dans `worker/`, puis pousse le site. Les formulaires déjà publiés doivent continuer à fonctionner avec la nouvelle version.

## Lancer

Serveur `legantis-site`, port 5195, déclaré dans `~/.claude/launch.json`.
