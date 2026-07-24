from django.db import models
from django.utils import timezone


class Vente(models.Model):
    date_vente = models.DateTimeField(default=timezone.now)
    utilisateur = models.ForeignKey('auth.User', on_delete=models.SET_NULL, null=True, blank=True)

    tiers_payant_cnas = models.BooleanField(default=False)
    numero_assure_cnas = models.CharField(max_length=50, blank=True)
    nom_patient = models.CharField(max_length=150, blank=True)

    montant_total = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    montant_rembourse_cnas = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    montant_a_charge_patient = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    class Meta:
        ordering = ['-date_vente']
        verbose_name = "Vente"
        verbose_name_plural = "Ventes"

    def __str__(self):
        return f"Vente #{self.id} - {self.date_vente.strftime('%d/%m/%Y %H:%M')}"

    def recalculer_totaux(self):
        """Recalcule les 3 montants à partir des lignes. Appelée après ajout des lignes."""
        lignes = self.lignes.all()
        self.montant_total = sum(l.montant_ligne for l in lignes)
        self.montant_rembourse_cnas = sum(l.montant_rembourse_ligne for l in lignes)
        self.montant_a_charge_patient = self.montant_total - self.montant_rembourse_cnas
        self.save()


class LigneVente(models.Model):
    vente = models.ForeignKey(Vente, on_delete=models.CASCADE, related_name='lignes')
    produit = models.ForeignKey('produits.Produit', on_delete=models.PROTECT)
    quantite = models.PositiveIntegerField()
    prix_unitaire = models.DecimalField(max_digits=10, decimal_places=2)
    taux_remboursement_applique = models.DecimalField(max_digits=5, decimal_places=2, default=0)

    class Meta:
        verbose_name = "Ligne de vente"
        verbose_name_plural = "Lignes de vente"

    def __str__(self):
        return f"{self.produit} x{self.quantite}"

    @property
    def montant_ligne(self):
        return self.prix_unitaire * self.quantite

    @property
    def montant_rembourse_ligne(self):
        if not self.vente.tiers_payant_cnas:
            return 0
        return round(self.montant_ligne * (self.taux_remboursement_applique / 100), 2)