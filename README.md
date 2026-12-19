# stellio-color-profiles

Profils de couleur partagés par la communauté Stellio : des **recettes de mélange de filaments** (couleur obtenue, composition, températures, auteur), créées avec le plugin *Color lab*. Tout est en domaine public (CC0).

- Site : https://stellio-app.github.io/stellio-color-profiles/
- Liste lue par le plugin : `https://stellio-app.github.io/stellio-color-profiles/index.json`
- Format : [SCHEMA.md](SCHEMA.md)

## Comment un profil arrive ici
1. Dans Stellio, plugin *Color lab* → onglet *Mes recettes* → **Partager** (pseudo + accord CC0, aucun compte GitHub).
2. Le Worker `stellio-profiles-relay` revalide le profil et ouvre une issue, label `profil-en-attente`.
3. Un mainteneur pose le label **`approuve`** : le workflow `moderate.yml` valide à nouveau, écrit `profiles/<nom>-<hash>.json`, reconstruit `index.json` (+ `docs/index.json`, servi par GitHub Pages), commente et ferme l'issue (`publie`). Profil invalide : label `refuse` et explication.
4. Modération automatique : définir la variable de dépôt `AUTO_APPROVE` à `true` (Settings → Secrets and variables → Actions → Variables). Seules les issues créées avec le label `profil-en-attente` (donc par le Worker ou un collaborateur) sont traitées.

## Mise en place du dépôt
- Public, branche `main`, GitHub Pages sur `main` / dossier `/docs`.
- Labels à créer : `profil-en-attente`, `approuve`, `refuse`, `publie`.
- Actions : *Read and write permissions* pour le `GITHUB_TOKEN` (Settings → Actions → General).
- Jeton fine-grained du Worker : *Issues : Read and write* sur ce seul dépôt.

## Retirer un profil sans terminal
Supprimer le fichier dans `profiles/` depuis l'interface GitHub : le workflow `rebuild.yml` reconstruit tout seul `index.json` et `docs/index.json` (il peut aussi être lancé à la main : Actions → Reconstruire l'index → Run workflow).

## Développement
```sh
python3 -m unittest discover -s tests
python3 scripts/profiles.py build     # reconstruit index.json et docs/index.json
```

---

# English

Community-shared **filament mix recipes** (resulting color, composition, temperatures, author) made with Stellio's *Color lab* plugin, all CC0. Submissions come from the plugin through a dedicated relay (no GitHub account needed) as issues labelled `profil-en-attente`; a maintainer adds the `approuve` label (or set the repository variable `AUTO_APPROVE=true`) and the workflow validates the profile, writes it to `profiles/`, rebuilds `index.json` and closes the issue. See [SCHEMA.md](SCHEMA.md) for the format.
