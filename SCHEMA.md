# Format d'un profil / Profile format

```json
{
  "v": 1,
  "id": "d220f208017c",
  "name": "Rose poudré",
  "brand": "",
  "material": "PLA",
  "color": "#F3C9D6",
  "diameter": 1.75,
  "temps": { "nozzle": 210, "bed": 60 },
  "note": "Imprime très bien à 0,2 mm",
  "author": "marie-3d",
  "added": "2026-12-12",
  "owner": "64 caractères hexadécimaux (SHA-256 de la clé secrète de l'auteur)",
  "mix": [
    { "name": "Rose", "brand": "", "material": "PLA", "color": "#F2A7C3", "pct": 62 },
    { "name": "Blanc", "brand": "", "material": "PLA", "color": "#F4F1EC", "pct": 38 }
  ]
}
```

| Champ | Règle |
|---|---|
| `name` | 2 à 60 caractères |
| `color` | `#RRGGBB` majuscules (résultat du mélange, gamma 2,2) |
| `material` | lettres, chiffres, `+`, `-`, espace, 16 max |
| `mix` | 1 à 4 composants, `pct` entiers, somme 100 |
| `temps` | facultatif : `nozzle` 150–450, `bed` 0–150 |
| `note` | 300 max, sans `<`, `>` ni backticks |
| `owner` | facultatif : SHA-256 (64 hex) de la clé qui permet à l'auteur de supprimer son profil |
| `author` | 2 à 24 : lettres, chiffres, espace, `.`, `_`, `-` |

Jamais de prix, de quantité en stock ni d'emplacement. `id` = SHA-1 (12 premiers caractères) de `[nom en minuscules, couleur, [[couleur, pct], …]]`.
