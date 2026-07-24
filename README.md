# 💊 Pharmacie Stock — Application de gestion de stock pharmaceutique

Application web de gestion de stock pour pharmacie, développée avec Django et SQLite. Conçue pour le marché algérien avec prise en charge du tiers payant CNAS.

## ✨ Fonctionnalités

- **Catalogue produits** : fiches DCI, dosage, forme, laboratoire, code-barres, prix, classe (libre / sur ordonnance / stupéfiant)
- **Gestion des lots** : traçabilité complète par numéro de lot, date de péremption, rotation automatique FEFO (First Expired, First Out)
- **Alertes** : péremption (périmé / critique < 30j / proche < 90j) et stock bas par seuil configurable
- **Ventes** : panier, sortie de stock FEFO automatique, tiers payant CNAS avec calcul du montant remboursé / à charge du patient, reçu exportable en PDF
- **Inventaire** : sessions de comptage tournant, calcul automatique des écarts, ajustement du stock à la clôture
- **Tableau de bord** : valeur du stock, ventes du jour et sur 30 jours, produits les plus vendus, produits dormants
- **Utilisateurs et rôles** : Titulaire (accès complet) / Employé (accès aux opérations courantes)
- **Emplacements** : réserve, comptoir, frigo (chaîne du froid), armoire sécurisée (stupéfiants)

## 🛠️ Stack technique

- Python / Django
- SQLite
- Bootstrap 5 + Bootstrap Icons
- xhtml2pdf (export PDF)
- python-decouple (gestion de la configuration)

## 🚀 Installation

### 1. Cloner le dépôt

```bash
git clone https://github.com/iramme/pharmacie-stock.git
cd pharmacie-stock
```

### 2. Créer et activer l'environnement virtuel

```bash
python -m venv venv
```

Windows :
```bash
venv\Scripts\activate
```

Mac / Linux :
```bash
source venv/bin/activate
```

### 3. Installer les dépendances

```bash
pip install -r requirements.txt
```

### 4. Configurer les variables d'environnement

Copier `.env.example` vers `.env` :

```bash
copy .env.example .env
```

Générer une clé secrète et la placer dans `.env` :

```bash
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

### 5. Appliquer les migrations

```bash
python manage.py migrate
```

### 6. Créer un compte administrateur

```bash
python manage.py createsuperuser
```

Puis, dans l'admin (`/admin/`), ouvrir la fiche de cet utilisateur et définir son **rôle sur "Titulaire"** dans la section Profil (obligatoire pour accéder au tableau de bord).

### 7. Lancer le serveur

```bash
python manage.py runserver
```

Ouvrir [http://127.0.0.1:8000/](http://127.0.0.1:8000/)

## 👥 Rôles utilisateurs

| Rôle | Accès |
|---|---|
| **Titulaire** | Toutes les fonctionnalités, y compris le tableau de bord et l'administration |
| **Employé** | Produits, réception, ventes, inventaire, alertes (pas le tableau de bord ni l'admin) |

Les nouveaux comptes créés depuis l'admin ont le rôle "Employé" par défaut.

## 💾 Sauvegarde de la base de données

Exécuter régulièrement, avant toute manipulation importante :

```bash
python backup.py
```

Les sauvegardes sont créées dans le dossier `backups/`, horodatées.

## 📁 Structure du projet


pharmacie_stock/
├── produits/ # Catalogue produits, catégories
├── stock/ # Lots, emplacements, mouvements, logique FEFO
├── fournisseurs/ # Fournisseurs
├── ventes/ # Ventes, panier, tiers payant CNAS
├── inventaire/ # Sessions d'inventaire, comptage, écarts
├── alertes/ # Détection péremption / stock bas
├── dashboard/ # Tableau de bord et statistiques
├── comptes/ # Profils utilisateurs et rôles
├── templates/ # Templates HTML
├── static/ # CSS
└── backup.py # Script de sauvegarde
