from django.db import models


class Categorie(models.Model):
    nom = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)

    class Meta:
        ordering = ['nom']
        verbose_name = "Catégorie"
        verbose_name_plural = "Catégories"

    def __str__(self):
        return self.nom


class Produit(models.Model):
    FORME_CHOICES = [
        ('comprime', 'Comprimé'),
        ('gelule', 'Gélule'),
        ('sirop', 'Sirop'),
        ('injectable', 'Injectable'),
        ('pommade', 'Pommade / Crème'),
        ('gouttes', 'Gouttes'),
        ('autre', 'Autre'),
    ]

    CLASSE_CHOICES = [
        ('libre', 'Vente libre'),
        ('sur_ordonnance', 'Sur ordonnance'),
        ('stupefiant', 'Stupéfiant / Psychotrope'),
    ]

    # Identification
    nom_commercial = models.CharField(max_length=200)
    dci = models.CharField("DCI (Dénomination Commune Internationale)", max_length=200, blank=True)
    code_barre = models.CharField(max_length=50, unique=True, blank=True, null=True)
    laboratoire = models.CharField(max_length=150, blank=True)

    # Classification
    categorie = models.ForeignKey(Categorie, on_delete=models.SET_NULL, null=True, related_name='produits')
    forme = models.CharField(max_length=20, choices=FORME_CHOICES, default='comprime')
    dosage = models.CharField(max_length=50, blank=True, help_text="Ex: 500mg, 1g")
    classe = models.CharField(max_length=20, choices=CLASSE_CHOICES, default='libre')

    # Prix
    prix_achat = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    prix_vente = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    taux_remboursement_cnas = models.DecimalField(
        max_digits=5, decimal_places=2, default=0,
        help_text="Pourcentage remboursé par la CNAS (0 à 100)"
    )

    # Conservation
    necessite_chaine_froid = models.BooleanField(default=False)

    # Seuils de stock
    stock_min = models.PositiveIntegerField(default=10, help_text="Seuil d'alerte stock bas")

    actif = models.BooleanField(default=True)
    date_creation = models.DateTimeField(auto_now_add=True)
    date_modification = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['nom_commercial']
        verbose_name = "Produit"
        verbose_name_plural = "Produits"

    def __str__(self):
        return f"{self.nom_commercial} ({self.dosage})" if self.dosage else self.nom_commercial

    @property
    def stock_total(self):
        """Somme des quantités de tous les lots actifs de ce produit."""
        from stock.models import Lot
        total = Lot.objects.filter(produit=self, quantite__gt=0).aggregate(
            models.Sum('quantite')
        )['quantite__sum']
        return total or 0

    @property
    def stock_bas(self):
        return self.stock_total <= self.stock_min