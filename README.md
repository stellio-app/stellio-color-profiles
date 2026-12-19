# stellio-color-profiles

Profils de couleur partagés par la communauté Stellio : des **recettes de mélange de filaments** (couleur obtenue, composition, températures, auteur), créées avec le plugin *Color lab*. Tout est en domaine public (CC0).

- Site : https://stellio-app.github.io/stellio-color-profiles/
- Liste lue par le plugin : `https://stellio-app.github.io/stellio-color-profiles/index.json`
- Format : [SCHEMA.md](SCHEMA.md)

## Comment un profil arrive ici
1. Dans Stellio, plugin *Color lab* → onglet *Mes recettes* → **Partager** (pseudo + accord CC0, aucun compte GitHub).
2. Le Worker `stellio-profiles-relay` revalide le profil et ouvre une issue, label `profil-en-attente`.
3. Le workflow `moderate.yml` valide à nouveau, écrit `profiles/<nom>-<hash>.json`, reconstruit `index.json` (+ `docs/index.json`, servi par GitHub Pages) et ferme l'issue (`publie`). Profil invalide : label `refuse` et explication en commentaire. **Publication automatique par défaut** ; pour exiger ton accord, crée la variable de dépôt `MANUAL_APPROVE` = `true` (Settings → Secrets and variables → Actions → Variables) : il faudra alors poser le label `approuve`.
4. Seules les issues créées avec le label `profil-en-attente` sont traitées (seul un collaborateur, donc le Worker, peut poser un label à la création).

## Anti-spam
- Relais (Worker) : 5 partages par jour et par adresse IP, 3 par installation, 100 au total, 2 minutes minimum entre deux partages, 15 recettes partagées au plus par installation (libérées quand elle en retire une). Réglable par variables du Worker : `MAX_PER_IP`, `MAX_PER_CLIENT`, `MAX_PER_DAY`, `COOLDOWN_SECONDS`, `MAX_ACTIVE_PER_CLIENT`, `MAX_DELETE_PER_IP`.
- Dépôt : `MAX_PROFILES` (variable de dépôt, 2000 par défaut) : au-delà, les nouveaux profils sont refusés.
- Plugin : 20 secondes minimum entre deux envois.

## Supprimer un profil
- **Par son auteur** : bouton *Retirer du site* dans Color lab. Le plugin garde une clé secrète par recette partagée (seul son hash SHA-256, champ `owner`, est public). Le Worker vérifie la clé, puis ouvre une issue `suppression` ; le workflow `delete.yml` retire le fichier et reconstruit l'index. Un profil encore en attente est simplement fermé.
- **Par toi** : supprimer le fichier dans `profiles/` depuis GitHub ; `rebuild.yml` reconstruit l'index.

## Notifications
Chaque partage ouvre une issue : pour ne plus être notifié, mets le dépôt en *Watch → Ignore* (ou *Custom* sans *Issues*).

## Mise en place du dépôt
- Public, branche `main`, GitHub Pages sur `main` / dossier `/docs`.
- Labels à créer : `profil-en-attente`, `approuve`, `refuse`, `publie`, `suppression`.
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

Community-shared **filament mix recipes** (resulting color, composition, temperatures, author) made with Stellio's *Color lab* plugin, all CC0. Submissions come from the plugin through a dedicated relay (no GitHub account needed) as issues labelled `profil-en-attente`; the workflow validates the profile, writes it to `profiles/`, rebuilds `index.json` and closes the issue (set the repository variable `MANUAL_APPROVE=true` to require the `approuve` label). Authors can remove their own profiles from the plugin (`suppression` issues, checked by the relay with a secret key whose SHA-256 is stored as `owner`). See [SCHEMA.md](SCHEMA.md) for the format.
