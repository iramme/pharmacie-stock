from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver


class Profil(models.Model):
    ROLE_CHOICES = [
        ('titulaire', 'Titulaire'),
        ('employe', 'Employé'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profil')
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='employe')
    telephone = models.CharField(max_length=20, blank=True)

    class Meta:
        verbose_name = "Profil"
        verbose_name_plural = "Profils"

    def __str__(self):
        return f"{self.user.username} ({self.get_role_display()})"

    @property
    def est_titulaire(self):
        return self.role == 'titulaire'


@receiver(post_save, sender=User)
def creer_profil_automatiquement(sender, instance, created, **kwargs):
    """Crée automatiquement un Profil (rôle employé par défaut) à chaque nouvel utilisateur."""
    if created:
        Profil.objects.create(user=instance)