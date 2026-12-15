# API EquipIT : contrat des routes

Cette page décrit ce que l'API expose et comment l'appeler. Elle s'adresse à la personne qui développe le client (le front, ou un test manuel).

- Toutes les routes sont préfixées par `/api/`.
- Les corps de requête et de réponse sont en JSON (`Content-Type: application/json`).
- Aucune authentification n'est demandée.
- La documentation interactive (Swagger) est sur `/docs/`, le schéma OpenAPI sur `/schema/`.

## Vue d'ensemble

| Route | Rôle | Succès | Erreurs possibles |
|---|---|---|---|
| `GET /api/equipment/` | Lister les équipements | 200 | aucune |
| `PUT /api/equipment/<id>/borrow/` | Emprunter un équipement | 200 | 400, 404 |
| `PUT /api/equipment/<id>/return/` | Retourner un équipement | 200 | 400, 404 |

## Format d'un équipement

| Champ | Type | Description |
|---|---|---|
| `id` | entier | identifiant de l'équipement |
| `name` | texte | nom de l'équipement |
| `category` | texte | catégorie de l'équipement |
| `is_available` | booléen | `true` si l'équipement peut être emprunté |
| `borrower_first_name` | texte | prénom du dernier emprunteur, `""` si jamais emprunté |
| `borrower_last_name` | texte | nom du dernier emprunteur, `""` si jamais emprunté |
| `borrowed_at` | date ou `null` | date du dernier emprunt, `null` si jamais emprunté |
| `returned_at` | date ou `null` | date du dernier retour, `null` tant que l'équipement est emprunté |

Les dates sont au format ISO 8601 avec décalage horaire, par exemple `2026-12-13T15:37:32.800279+01:00`.

## Formes d'erreur

Deux formes existent, selon l'origine de l'erreur :

- **Erreur de validation du corps** (`borrow` uniquement) : un dictionnaire par champ, `{"<champ>": ["<message>"]}`.
- **Erreur métier ou équipement inconnu** : `{"detail": "<message>"}`.

---

## Lister les équipements

`GET /api/equipment/`

Renvoie tous les équipements dans une liste simple (sans pagination). La liste est vide (`[]`) s'il n'y a aucun équipement.

### Réponse 200

```json
[
  {
    "id": 2,
    "name": "Chariot",
    "category": "Vehicle",
    "is_available": true,
    "borrower_first_name": "",
    "borrower_last_name": "",
    "borrowed_at": null,
    "returned_at": null
  }
]
```

---

## Emprunter un équipement

`PUT /api/equipment/<id>/borrow/`

Enregistre l'emprunt d'un équipement disponible par une personne.

### Requête

```json
{
  "first_name": "Pierre",
  "last_name": "Jean"
}
```

| Champ | Type | Obligatoire | Règle |
|---|---|---|---|
| `first_name` | texte | oui | non vide, 80 caractères maximum, espaces de début et de fin retirés |
| `last_name` | texte | oui | non vide, 80 caractères maximum, espaces de début et de fin retirés |

### Réponse 200 : équipement mis à jour

```json
{
  "id": 2,
  "name": "Chariot",
  "category": "Vehicle",
  "is_available": false,
  "borrower_first_name": "Pierre",
  "borrower_last_name": "Jean",
  "borrowed_at": "2026-12-13T15:37:32.800279+01:00",
  "returned_at": null
}
```

Par rapport à l'état avant l'appel : `is_available` passe à `false`, l'emprunteur est enregistré, `borrowed_at` reçoit la date de l'appel et `returned_at` est remis à `null` (il sera renseigné au retour).

### Erreurs

| Cas | Code |
|---|---|
| Corps invalide (champ vide) | 400 |
| Équipement déjà emprunté | 400 |
| Identifiant d'équipement inconnu | 404 |

Le corps est contrôlé avant la recherche de l'équipement : un corps invalide avec un identifiant inconnu donne donc 400, pas 404.

**400, corps invalide** (par exemple `last_name` vide) :

```json
{
  "last_name": ["Ce champ ne peut être vide."]
}
```

**400, équipement déjà emprunté** :

```json
{
  "detail": "Équipement déjà emprunté"
}
```

**404, identifiant inconnu** :

```json
{
  "detail": "Équipement introuvable"
}
```

---

## Retourner un équipement

`PUT /api/equipment/<id>/return/`

Enregistre le retour d'un équipement actuellement emprunté.

### Requête

Pas de corps : seul l'identifiant dans l'URL est nécessaire.

### Réponse 200 : équipement mis à jour

```json
{
  "id": 2,
  "name": "Chariot",
  "category": "Vehicle",
  "is_available": true,
  "borrower_first_name": "Pierre",
  "borrower_last_name": "Jean",
  "borrowed_at": "2026-12-13T15:37:32.800279+01:00",
  "returned_at": "2026-12-13T15:43:37.284118+01:00"
}
```

Par rapport à l'état avant l'appel : `is_available` repasse à `true` et `returned_at` reçoit la date de l'appel. Le dernier emprunteur et `borrowed_at` sont conservés : seul le dernier emprunt est mémorisé, pas l'historique.

### Erreurs

| Cas | Code |
|---|---|
| Équipement déjà disponible (rien à retourner) | 400 |
| Identifiant d'équipement inconnu | 404 |

**400, équipement déjà disponible** :

```json
{
  "detail": "Équipement disponible"
}
```

**404, identifiant inconnu** :

```json
{
  "detail": "Équipement introuvable"
}
```
