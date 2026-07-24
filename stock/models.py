from django.db import models
from django.utils import timezone
from datetime import timedelta


class Emplacement(models.Model):
    TYPE_CHOICES = [
        ('reserve', 'Réserve'),
        ('comptoir', 'Comptoir / Rayon'),
        ('frigo', 'Frigo (chaîne du froid)'),
        ('armoire_securisee', 'Armoire sécurisée (stupéfiants)'),
    ]
    nom = models.CharField(max_length=100)
    type_emplacement = models.CharField(max_length=20, choices=TYPE_CHOICES, default='reserve')

    def __str__(self):
        return f"{self.nom} ({self.get_type_emplacement_display()})"


class Lot(models.Model):
    produit = models.ForeignKey('produits.Produit', on_delete=models.CASCADE, related_name='lots')
    fournisseur = models.ForeignKey('fournisseurs.Fournisseur', on_delete=models.SET_NULL, null=True, blank=True)
    emplacement = models.ForeignKey(Emplacement, on_delete=models.SET_NULL, null=True, blank=True)

    numero_lot = models.CharField(max_length=100)
    date_reception = models.DateField(default=timezone.now)
    date_peremption = models.DateField()
    quantite = models.PositiveIntegerField(default=0)
    quantite_initiale = models.PositiveIntegerField(default=0)
    prix_achat_unitaire = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    class Meta:
        ordering = ['date_peremption']  # FEFO par défaut : le plus proche de la péremption en premier
        verbose_name = "Lot"
        verbose_name_plural = "Lots"

    def __str__(self):
        return f"{self.produit.nom_commercial} - Lot {self.numero_lot} (péremption {self.date_peremption})"

    @property
    def jours_avant_peremption(self):
        return (self.date_peremption - timezone.now().date()).days

    @property
    def statut_peremption(self):
        jours = self.jours_avant_peremption
        if jours < 0:
            return 'perime'
        elif jours <= 30:
            return 'critique'
        elif jours <= 90:
            return 'proche'
        else:
            return 'ok'


class MouvementStock(models.Model):
    TYPE_CHOICES = [
        ('entree', 'Entrée (réception)'),
        ('sortie', 'Sortie (vente)'),
        ('ajustement', 'Ajustement (inventaire)'),
        ('retour', 'Retour fournisseur'),
        ('perte', 'Perte / Casse / Périmé'),
    ]

    lot = models.ForeignKey(Lot, on_delete=models.CASCADE, related_name='mouvements')
    type_mouvement = models.CharField(max_length=20, choices=TYPE_CHOICES)
    quantite = models.IntegerField(help_text="Positif pour entrée, négatif pour sortie")
    date_mouvement = models.DateTimeField(auto_now_add=True)
    commentaire = models.CharField(max_length=255, blank=True)
    utilisateur = models.ForeignKey('auth.User', on_delete=models.SET_NULL, null=True, blank=True)

    class Meta:
        ordering = ['-date_mouvement']
        verbose_name = "Mouvement de stock"
        verbose_name_plural = "Mouvements de stock"

    def __str__(self):
        return f"{self.get_type_mouvement_display()} - {self.lot} ({self.quantite})"