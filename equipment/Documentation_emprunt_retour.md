## Emprunt et retour d'équipement

### Ce qui est livré

Deux méthodes ont été ajoutées dans `EquipmentService` (`equipment/services.py`) :

- `borrow_equipment(equipment_id, first_name, last_name)` : enregistre l'emprunt d'un équipement. Un équipement déjà emprunté ne peut pas être emprunté une seconde fois.
- `return_equipment(equipment_id)` : enregistre le retour d'un équipement. Un équipement déjà disponible ne peut pas être retourné.

### Où se trouve la logique

Toute la logique métier est dans `equipment/services.py`, et nulle part ailleurs : ni dans les vues, ni dans le modèle. C'est la séparation des responsabilités (SRP) : chaque méthode a un seul rôle, et la recherche d'un équipement est isolée dans `find_equipment`.

### Les trois exceptions

| Exception | Levée quand |
|---|---|
| `EquipmentNotFoundError` | l'id n'existe pas (levée par `find_equipment`, utilisée par les deux méthodes) |
| `EquipmentUnavailableError` | on emprunte un équipement déjà emprunté |
| `EquipmentAlreadyAvailableError` | on retourne un équipement déjà disponible |

### Choix de conception

- Les dates `borrowed_at` et `returned_at` sont posées automatiquement par le service avec `timezone.now()` au moment de l'appel : l'appelant n'a pas à les fournir.
- À l'emprunt, `returned_at` est remis à `None`. Au retour, `borrowed_at` et les noms de l'emprunteur sont conservés.
- Seul le dernier emprunt est conservé (dernier emprunteur et ses dates), pas tout l'historique. Un historique complet demanderait une table séparée.
- `@transaction.atomic` garantit que l'opération est réalisée entièrement ou pas du tout.

### Vérification

Les tests unitaires préchargés n'étant pas présents dans le projet de départ, les tests ont été écrits d'après l'énoncé, dans `equipment/tests/test_services.py`. Il y a 6 tests : 2 méthodes × 3 cas (réussi, refusé, introuvable).

- Lancer les tests : `uv run pytest` (6 tests verts).
- Pour chaque contrôle, la preuve a été faite en cassant temporairement le code : le test passe au rouge, puis revient au vert une fois le code rétabli. Les tests détectent donc bien un défaut.
- Une vérification manuelle a aussi été faite dans le shell Django (`manage.py shell`) : état d'un équipement avant et après un emprunt puis un retour, et contrôle qu'un refus (emprunt d'un équipement emprunté, retour d'un équipement disponible) ne modifie rien en base.
