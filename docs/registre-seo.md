# Registre des pages

`config/registre-seo.json` déclare chaque page du site une seule fois. Le sitemap en est tiré, et `outils/registre_seo.py` compare le registre, les fichiers et le sitemap.

## Champs

| Champ | Rôle |
|---|---|
| `cle` | nom stable de la page, unique |
| `chemin` | adresse, minuscules et tirets, barre finale |
| `langue` | `fr`, `en` ou `ar` |
| `type` | `accueil`, `service`, `logiciel`, `guide`, `preuve`, `conversion`, `marque`, `legal`, `recrutement`, `demonstration`, `technique` |
| `statut` | `publiee`, ou `brouillon` (dans ce cas, aucun fichier dans `site/` : tout ce dossier est publié) |
| `indexation` | `index` (au sitemap) ou `noindex` (jamais au sitemap, balise obligatoire dans la page) |
| `groupe` | les pages d'un même groupe sont des traductions : le hreflang du sitemap en découle |
| `produit`, `grappe` | rattachement, facultatif |

Le titre, la description et le canonical restent dans la page : le registre ne les recopie pas. La date `lastmod` vient de git (`outils/lastmod.py`).

## Ajouter ou retirer une page

1. Écrire la page dans `site/` et sa ligne dans le registre.
2. Réécrire le sitemap :

```bash
python3 outils/registre_seo.py --sitemap
```

3. Dater les pages :

```bash
python3 outils/lastmod.py
```

4. Contrôler :

```bash
python3 outils/registre_seo.py
```

## Déplacer une page

GitHub Pages n'envoie pas de redirection 301 depuis une adresse choisie. Le remplacement est une page de renvoi immédiat (`meta refresh` à 0 seconde et canonical), que Google traite comme une redirection permanente. Déclarer `source`, `cible` et `raison` dans `config/redirections.json`, retirer l'ancienne page du registre et de `site/`, puis :

```bash
python3 outils/registre_seo.py --renvois
```

Sont refusés : une boucle, une chaîne, une cible externe, l'accueil comme cible, une page absente.

## Après la mise en ligne

```bash
python3 outils/audit_en_ligne.py
```

Lecture seule, une centaine de requêtes au plus. Contrôle les codes HTTP, le vrai 404, les redirections http et www, `robots.txt`, le sitemap, l'égalité avec les fichiers locaux et le `noindex` des espaces privés.

## Inventaire

```bash
python3 outils/registre_seo.py --export routes.csv
```

Ne pas déposer cet export dans le dépôt s'il est enrichi de données commerciales : le dépôt est public.
