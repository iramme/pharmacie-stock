from django.db import models
from django.utils import timezone


class SessionInventaire(models.Model):
    STATUT_CHOICES = [
        ('en_cours', 'En cours'),
        ('cloture', 'Clôturé'),
    ]

    nom = models.CharField(max_length=150, help_text="Ex: Inventaire trimestriel - Antalgiques")
    date_debut = models.DateTimeField(default=timezone.now)
    date_cloture = models.DateTimeField(null=True, blank=True)
    statut = models.CharField(max_length=20, choices=STATUT_CHOICES, default='en_cours')
    utilisateur = models.ForeignKey('auth.User', on_delete=models.SET_NULL, null=True, blank=True)

    class Meta:
        ordering = ['-date_debut']
        verbose_name = "Session d'inventaire"
        verbose_name_plural = "Sessions d'inventaire"

    def __str__(self):
        return f"{self.nom} ({self.get_statut_display()})"


class LigneInventaire(models.Model):
    session = models.ForeignKey(SessionInventaire, on_delete=models.CASCADE, related_name='lignes')
    lot = models.ForeignKey('stock.Lot', on_delete=models.CASCADE, related_name='lignes_inventaire')

    quantite_theorique = models.IntegerField(help_text="Quantité en base au moment du comptage")
    quantite_comptee = models.IntegerField(null=True, blank=True, help_text="Quantité comptée physiquement")
    date_comptage = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name = "Ligne d'inventaire"
        verbose_name_plural = "Lignes d'inventaire"

    def __str__(self):
        return f"{self.lot} — théorique {self.quantite_theorique}"

    @property
    def ecart(self):
        if self.quantite_comptee is None:
            return None
        return self.quantite_comptee - self.quantite_theorique