# Schéma relationnel et dictionnaire de données : HOTEL MANAGER

Base SQLite, 12 tables. Les montants sont des entiers en Ariary. Les dates sont en texte ISO (AAAA-MM-JJ).

## 1. Schéma relationnel

```mermaid
erDiagram
    ROLE ||--o{ UTILISATEUR : "possède"
    UTILISATEUR ||--o{ JOURNAL_ACTION : "génère"
    UTILISATEUR ||--o{ RESERVATION : "crée"
    UTILISATEUR ||--o{ PAIEMENT : "saisit"
    UTILISATEUR ||--o{ CONSOMMATION : "ajoute"
    UTILISATEUR ||--o{ ENTRETIEN : "est assigné à"
    CATEGORIE_CHAMBRE ||--o{ CHAMBRE : "classe"
    CLIENT ||--o{ RESERVATION : "effectue"
    CHAMBRE ||--o{ RESERVATION : "est réservée"
    CHAMBRE ||--o{ ENTRETIEN : "nécessite"
    RESERVATION ||--o{ PAIEMENT : "reçoit"
    RESERVATION ||--o{ CONSOMMATION : "cumule"
    RESERVATION ||--o| FACTURE : "produit"
    SERVICE_HOTEL ||--o{ CONSOMMATION : "est consommé"
```

## 2. Dictionnaire de données

Légende : PK = clé primaire, FK = clé étrangère, NN = non nul, UQ = unique.

### categorie_chambre
| Champ | Type | Contraintes | Rôle |
|---|---|---|---|
| id_categorie | INTEGER | PK, auto | Identifiant |
| libelle | TEXT | NN, UQ | Nom (Simple, Double, Suite) |
| capacite | INTEGER | NN, > 0 | Nombre maximal de personnes |
| tarif_base | INTEGER | NN, ≥ 0 | Prix par nuit |
| description | TEXT | | Détails |

### chambre
| Champ | Type | Contraintes | Rôle |
|---|---|---|---|
| id_chambre | INTEGER | PK, auto | Identifiant |
| numero | TEXT | NN, UQ | Numéro de la chambre |
| id_categorie | INTEGER | NN, FK → categorie_chambre | Catégorie |
| etage | INTEGER | NN | Étage |
| statut | TEXT | NN, défaut « disponible » | disponible, occupee, nettoyage, maintenance |
| actif | INTEGER | NN, défaut 1 | 0 = désactivée |

### role
| Champ | Type | Contraintes | Rôle |
|---|---|---|---|
| id_role | INTEGER | PK, auto | Identifiant |
| nom | TEXT | NN, UQ | Nom du rôle |
| description | TEXT | | Description |

### utilisateur
| Champ | Type | Contraintes | Rôle |
|---|---|---|---|
| id_utilisateur | INTEGER | PK, auto | Identifiant |
| nom | TEXT | NN | Nom affiché |
| login | TEXT | NN, UQ | Identifiant de connexion |
| password_hash | TEXT | NN | Mot de passe haché avec sel (jamais en clair) |
| id_role | INTEGER | NN, FK → role | Rôle |
| actif | INTEGER | NN, défaut 1 | 0 = compte désactivé |
| date_creation | TEXT | NN | Date de création |

### journal_action
| Champ | Type | Contraintes | Rôle |
|---|---|---|---|
| id_action | INTEGER | PK, auto | Identifiant |
| id_utilisateur | INTEGER | NN, FK → utilisateur | Auteur de l'action |
| date_action | TEXT | NN | Date et heure |
| action | TEXT | NN | Action effectuée |
| table_cible | TEXT | | Table concernée |
| id_cible | INTEGER | | Ligne concernée |
| details | TEXT | | Précisions |

### client
| Champ | Type | Contraintes | Rôle |
|---|---|---|---|
| id_client | INTEGER | PK, auto | Identifiant |
| nom | TEXT | NN | Nom |
| prenom | TEXT | NN | Prénom |
| telephone | TEXT | | Téléphone |
| email | TEXT | | E-mail |
| adresse | TEXT | | Adresse |
| piece_reference | TEXT | | Numéro de pièce d'identité |
| date_creation | TEXT | NN | Date d'enregistrement |

### reservation
| Champ | Type | Contraintes | Rôle |
|---|---|---|---|
| id_reservation | INTEGER | PK, auto | Identifiant |
| code | TEXT | NN, UQ | Code lisible (RES-0001) |
| id_client | INTEGER | NN, FK → client | Client |
| id_chambre | INTEGER | NN, FK → chambre | Chambre |
| date_reservation | TEXT | NN | Date de la réservation |
| date_arrivee | TEXT | NN | Arrivée prévue |
| date_depart | TEXT | NN, > arrivée | Départ prévu |
| nb_adultes | INTEGER | NN, ≥ 1 | Adultes |
| nb_enfants | INTEGER | NN, ≥ 0 | Enfants |
| tarif_nuit | INTEGER | NN, ≥ 0 | Tarif figé à la création |
| statut | TEXT | NN | en_attente, confirmee, en_cours, terminee, annulee |
| notes | TEXT | | Remarques |
| cree_par | INTEGER | NN, FK → utilisateur | Auteur |
| checkin_reel | TEXT | | Date réelle d'arrivée |
| checkout_reel | TEXT | | Date réelle de départ |

### paiement
| Champ | Type | Contraintes | Rôle |
|---|---|---|---|
| id_paiement | INTEGER | PK, auto | Identifiant |
| id_reservation | INTEGER | NN, FK → reservation | Réservation payée |
| date_paiement | TEXT | NN | Date |
| montant | INTEGER | NN, > 0 | Montant |
| mode | TEXT | NN | especes, carte, virement, mobile_money |
| reference | TEXT | | Référence de transaction |
| statut | TEXT | NN | confirme, annule, rembourse |
| saisi_par | INTEGER | NN, FK → utilisateur | Auteur |

### service_hotel
| Champ | Type | Contraintes | Rôle |
|---|---|---|---|
| id_service | INTEGER | PK, auto | Identifiant |
| libelle | TEXT | NN, UQ | Nom du service |
| prix | INTEGER | NN, ≥ 0 | Prix unitaire actuel |
| actif | INTEGER | NN, défaut 1 | 0 = retiré du catalogue |

### consommation
| Champ | Type | Contraintes | Rôle |
|---|---|---|---|
| id_consommation | INTEGER | PK, auto | Identifiant |
| id_reservation | INTEGER | NN, FK → reservation | Séjour concerné |
| id_service | INTEGER | NN, FK → service_hotel | Service consommé |
| date_consommation | TEXT | NN | Date |
| quantite | INTEGER | NN, > 0 | Quantité |
| prix_unitaire | INTEGER | NN, ≥ 0 | Prix figé au moment de la consommation |
| ajoute_par | INTEGER | NN, FK → utilisateur | Auteur |

### facture
| Champ | Type | Contraintes | Rôle |
|---|---|---|---|
| id_facture | INTEGER | PK, auto | Identifiant |
| numero | TEXT | NN, UQ | Numéro (FAC-AAAA-NNNN) |
| id_reservation | INTEGER | NN, UQ, FK → reservation | Une seule facture par séjour |
| date_emission | TEXT | NN | Date d'émission |
| total_hebergement | INTEGER | NN | Total des nuits |
| total_services | INTEGER | NN | Total des consommations |
| taxes | INTEGER | NN, défaut 0 | Taxes |
| total | INTEGER | NN | Montant total |
| statut | TEXT | NN | emise, annulee |

### entretien
| Champ | Type | Contraintes | Rôle |
|---|---|---|---|
| id_entretien | INTEGER | PK, auto | Identifiant |
| id_chambre | INTEGER | NN, FK → chambre | Chambre concernée |
| type_tache | TEXT | NN | nettoyage, maintenance |
| description | TEXT | | Détails |
| date_creation | TEXT | NN | Création de la tâche |
| date_fin | TEXT | | Fin de la tâche |
| statut | TEXT | NN | a_faire, en_cours, termine |
| assigne_a | INTEGER | FK → utilisateur | Personnel assigné (facultatif) |

## 3. Choix de conception

- **Intégrité** : clés étrangères activées à chaque connexion (`PRAGMA foreign_keys = ON`) et contraintes CHECK sur les valeurs.
- **Historique** : le tarif des réservations et le prix des consommations sont copiés au moment de l'opération. Une hausse de prix ne modifie pas les factures passées.
- **Pas de suppression physique** : on annule (réservation) ou on désactive (chambre, utilisateur, service).
- **Performance** : 7 index sur les colonnes de recherche et de jointure, notamment la détection des chevauchements de réservations.
- **Une facture par séjour** : garantie par `UNIQUE` sur `facture.id_reservation`.