# Structure de l'application EquipIT : choix et justifications

Ce document explique comment la requête traverse l'application, pourquoi le code est découpé en couches, et ce qui serait à adapter si les règles évoluaient. Le contrat des routes est décrit à part dans `Documentation_API.md`.

## Les couches

La règle qui guide le découpage : **plus on descend, moins le code connaît HTTP**.

| Couche | Fichier | Rôle | Ce qu'elle sait de HTTP |
|---|---|---|---|
| Routage | `config/urls.py`, `equipment/urls.py` | Associe une adresse (`/api/...`) à une vue via un router | les adresses |
| Vue API | `equipment/views.py` (`EquipmentViewSet`) | Lit la requête, appelle le service, **traduit** le résultat ou l'erreur en réponse HTTP | tout (codes, corps JSON) |
| Serializers | `equipment/serializers.py` | `BorrowRequestSerializer` valide le corps reçu, `EquipmentSerializer` fabrique le JSON de sortie | le format JSON, pas les codes |
| Composition | `equipment/composition.py` | `build_equipment_service()` construit le service en un seul endroit | rien |
| Service | `equipment/services.py` (`EquipmentService`) | Porte les règles métier : emprunter, retourner, retrouver un équipement | rien |
| Modèle | `equipment/models.py` (`Equipment`) | Décrit les données et les enregistre en base | rien |

## Le chemin d'une requête `PUT /api/equipment/2/borrow/`

1. `config/urls.py` envoie tout ce qui commence par `api/` vers `equipment/urls.py`.
2. Le router oriente la requête vers `EquipmentViewSet.borrow`.
3. `BorrowRequestSerializer` valide le corps. S'il est invalide, DRF répond 400 **avant** tout appel au service.
4. La vue obtient le service par `build_equipment_service()` : la dépendance est visible et construite à un seul endroit, pas créée en douce dans la vue.
5. Le service retrouve l'équipement (`find_equipment`), vérifie qu'il est disponible, enregistre l'emprunt et renvoie l'objet `Equipment`. Il ne connaît ni les serializers ni le JSON.
6. La vue passe cet objet à `EquipmentSerializer` pour fabriquer la réponse 200.

## Les erreurs : le service lève, la vue traduit

Le service **lève** des erreurs métier sans code HTTP ; la vue les **attrape** et choisit le code.

| Erreur métier (service) | Réponse HTTP (vue) |
|---|---|
| `EquipmentNotFoundError` | 404 `{"detail": "Équipement introuvable"}` |
| `EquipmentUnavailableError` | 400 `{"detail": "Équipement déjà emprunté"}` |
| `EquipmentAlreadyAvailableError` | 400 `{"detail": "Équipement disponible"}` |

Le service traduit aussi `DoesNotExist`, une exception de l'ORM, en `EquipmentNotFoundError` : la vue n'a jamais à connaître l'ORM. Conformément à l'énoncé, les erreurs métier donnent 400 (pas 409) et un équipement inconnu donne 404. Le corps est validé avant la recherche de l'équipement : un corps invalide avec un identifiant inconnu donne donc 400.

## Choix de conception

- **Une seule raison de changer par couche** : changer le texte d'un 404 ne touche que la vue ; changer la règle « déjà emprunté » ne touche que le service.
- **Un ViewSet minimal** : `EquipmentViewSet` n'hérite que de `ListModelMixin`, pas d'un `ModelViewSet` complet. L'API n'expose donc ni création ni suppression, et `borrow` et `return` sont ajoutés avec `@action`. L'URL `/return/` est posée avec `url_path="return"`, car `return` est un mot réservé de Python (la méthode s'appelle `unborrow`).
- **Contrat documenté dans le code** : `@extend_schema` (drf-spectacular) décrit le corps attendu et les codes 200, 400 et 404 de chaque action ; Swagger est sur `/docs/`.
- **Un seul emprunt mémorisé** : l'équipement garde le dernier emprunteur et ses dates, pas l'historique. Un historique complet demanderait une table séparée.
- **Tests par couche** : le service est testé sans HTTP (`test_services.py`), la composition à part (`test_composition.py`), et l'API de bout en bout avec les codes 200, 400 et 404 (`test_api.py`). L'ensemble compte 15 tests.

## Lecture SOLID

| Principe | Où il est visible dans ce code |
|---|---|
| **S** (responsabilité unique) | Une couche, une raison de changer (voir plus haut). `find_equipment` isole la recherche d'un équipement. |
| **I** (ségrégation des interfaces) | Le ViewSet n'hérite que du mixin dont il a besoin (`ListModelMixin`). |
| **D** (inversion des dépendances) | Partiel : la dépendance au service est visible et centralisée dans `composition.py`, mais la vue dépend encore de la classe concrète `EquipmentService`, sans contrat (protocole) intermédiaire. |
| **O** et **L** | Non démontrés ici : ajouter une règle oblige à modifier le service, et il n'y a pas d'héritage propre au projet. |

## Où un design pattern pourrait aider (non implémenté)

Aujourd'hui, une seule règle d'emprunt existe pour tous les équipements. Si elle dépendait un jour de la catégorie (durée maximale pour un véhicule, autorisation spéciale pour un portable), la modification tomberait dans `EquipmentService.borrow_equipment`, qui devrait comporter un `if/elif` par catégorie et serait rouverte à chaque nouvelle catégorie.

Le pattern **Strategy** s'y appliquerait, comme dans le projet Hamac :

- un contrat (protocole) de politique d'emprunt, avec une classe par catégorie qui ne contient que **sa** règle ;
- une énumération des catégories à la place du texte libre actuel : une valeur inconnue lève alors une erreur dès la conversion, et le constructeur du résolveur vérifie que chaque catégorie a sa politique, au lieu d'ignorer la règle en silence ;
- un résolveur qui reçoit une catégorie et renvoie la bonne politique, sans rien calculer ;
- une fonction `build_policy_resolver` dans `composition.py`, dont le résultat serait donné au service par son constructeur (`EquipmentService()` n'a aucun paramètre aujourd'hui).

Ce n'est pas implémenté : aucune règle ne varie aujourd'hui, et l'ajouter maintenant compliquerait le code sans bénéfice (l'énoncé demande d'observer l'opportunité, pas de la réaliser). Avec seulement deux ou trois catégories, un `if/elif` dans `borrow_equipment` resterait un compromis raisonnable ; le pattern devient rentable quand les règles se multiplient ou doivent être testées séparément. Le constructeur du service (`__init__`) serait de toute façon la première étape : c'est lui qui recevrait le résolveur.
