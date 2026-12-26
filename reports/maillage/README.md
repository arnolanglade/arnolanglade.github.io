# Maillage FR/EN

Les fichiers `before.json` et `after.json` décrivent les pages, les liens éditoriaux entrants et sortants, les encarts, les recommandations affichées, les termes et les traductions absentes. Une arête correspond à une destination distincte par page et par type de lien. Les liens de navigation, la newsletter et les cartes de recommandation sont exclus du maillage éditorial. Un lien vers un tag compte comme sortie éditoriale. Les recommandations sont comptées séparément.

## Résultats

| Mesure | EN avant | EN après | FR avant | FR après |
| --- | ---: | ---: | ---: | ---: |
| Articles | 39 | 39 | 12 | 12 |
| Conférences | 17 | 17 | 17 | 17 |
| Liens éditoriaux | 25 | 50 | 10 | 28 |
| Dont liens textuels | 1 | 25 | 1 | 18 |
| Dont encarts | 24 | 25 | 9 | 10 |
| Pages sans entrée éditoriale | 38 | 23 | 27 | 15 |
| Pages sans sortie éditoriale | 43 | 25 | 25 | 11 |
| Pages sans entrée ni sortie | 32 | 16 | 25 | 11 |
| Recommandations affichées | 106 | 155 | 25 | 65 |
| Pages de tags | 16 | 16 | 7 | 11 |

Le contrôle des liens internes de tout le site trouve une erreur avant et aucune après. Les huit destinations anglaises depuis une page française après modification restent accessibles et sont signalées dans le contenu. Les pages encore isolées comprennent notamment des versions de conférences sur un même sujet. Les cartes associées assurent aussi leur découverte sans répéter les mêmes liens dans tous les résumés.

## Reproduire

Hugo Extended 0.172.4 et Dart Sass sont nécessaires, comme dans le workflow du site. Python 3 suffit pour les scripts.

```sh
hugo --environment production --gc --minify --destination /tmp/maillage-public
python3 scripts/audit_maillage.py --public /tmp/maillage-public --output /tmp/maillage.json
python3 scripts/check_maillage.py --public /tmp/maillage-public
HUGO_PUBLIC=/tmp/maillage-public HUGO_AUDIT=/tmp/maillage.json python3 scripts/test_maillage.py
```

Pour reconstruire la référence sans changer de branche ni créer de worktree, exporter le commit initial dans un répertoire temporaire. La référence de ces rapports est `0bc4309`.

```sh
baseline=$(mktemp -d)
git archive 0bc4309 | tar -x -C "$baseline"
hugo --source "$baseline" --environment production --gc --minify --destination "$baseline/public"
python3 scripts/audit_maillage.py --public "$baseline/public" --revision 0bc4309 --output /tmp/maillage-before.json
```

L’audit utilise l’inventaire courant de Hugo pour les URL des articles et conférences. Ces URL sont inchangées entre les deux versions. `--revision` lit les métadonnées éditoriales de la révision indiquée.

## Maintenance

- Utiliser `{{< local-link page="/blog/..." label="texte du lien" >}}` pour un lien textuel localisé.
- Utiliser `{{< page-link page="/talks/..." >}}` pour un encart. Les chemins `/blog/...` et `/tags/...` sont également acceptés.
- Une référence absente fait échouer le build. Une traduction absente produit un avertissement et un lien marqué comme version anglaise.
- `related_posts` est une liste facultative de chemins Hugo, dans l’ordre souhaité. Les articles de la langue courante sont complétés par Hugo Related, avec les sujets `topics` et la collection `series`. Les liens déjà présents dans le texte sont préférés en dernier pour les suggestions automatiques.
- Les libellés et introductions des tags existants sont dans `data/topics.json`. Le drapeau `topic_featured` sélectionne les conférences affichées sur les pages thématiques. Les autres restent accessibles depuis les listes et leurs recommandations.
