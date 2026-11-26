# Guide d'utilisation : HOTEL MANAGER

## 1. Connexion

Au lancement, saisissez votre identifiant et votre mot de passe, puis cliquez sur « Se connecter ».
Les pages visibles dépendent de votre rôle (réceptionniste, comptable, etc.).
Pour changer d'utilisateur, cliquez sur « Déconnexion » en bas du menu.

## 2. Tableau de bord (Accueil)

Il affiche en un coup d'œil : le taux d'occupation, les arrivées et départs du jour, les recettes et les chambres par statut.

## 3. Gérer les clients

Page « Clients » :
- **Ajouter** : bouton « Nouveau client », remplir le nom, le prénom, le téléphone, l'e-mail et la pièce d'identité.
- **Modifier** : sélectionner un client dans le tableau puis cliquer sur « Modifier ».
- **Rechercher** : taper dans la zone de recherche.

## 4. Gérer les chambres

Page « Chambres » : ajouter une chambre (numéro, catégorie, étage) et suivre son statut.
Statuts : disponible, occupée, nettoyage, maintenance.

## 5. Scénario complet d'un séjour

1. **Réserver** : page « Réservations » → « Nouvelle réservation » → choisir le client, la chambre, les dates et le nombre de personnes.
   L'application refuse un chevauchement de dates ou un dépassement de capacité.
2. **Check-in** : sélectionner la réservation → « Check-in ». La chambre passe en « occupée ».
3. **Services** : « Consommations » → choisir un service (petit-déjeuner, blanchisserie…) et la quantité.
4. **Paiements** : « Paiements » → saisir le montant et le mode (espèces, carte, virement, mobile money).
   Un paiement ne peut pas dépasser le reste à payer.
5. **Check-out** : « Check-out ». Il n'est possible que si le solde est à zéro.
   La facture est créée automatiquement et la chambre passe en « nettoyage ».
6. **Facture** : « Facture PDF » génère le document à imprimer ou à envoyer.

## 6. Annuler une réservation

Sélectionner la réservation → « Annuler ». Elle n'est pas supprimée : son statut devient « annulée » et la chambre est de nouveau libre pour ces dates.

## 7. Entretien

Page « Entretien » : la gouvernante voit les tâches de nettoyage et de maintenance, et les marque comme terminées.
Une chambre terminée redevient disponible.

## 8. Paramètres (administrateur)

- **Utilisateurs** : créer un compte, choisir son rôle, activer ou désactiver un compte.
- **Sauvegarde** : crée une copie datée de la base de données.

## 9. Messages d'erreur fréquents

| Message | Cause | Solution |
|---|---|---|
| Chambre déjà réservée sur cette période | Dates qui se chevauchent | Changer les dates ou la chambre |
| Capacité dépassée | Trop de personnes pour la chambre | Choisir une plus grande chambre |
| Le paiement dépasse le reste à payer | Montant trop élevé | Saisir un montant plus petit |
| Solde impayé | Check-out avec un reste à payer | Enregistrer le paiement manquant |
| Droit refusé | Votre rôle n'autorise pas l'action | Demander à un utilisateur autorisé |