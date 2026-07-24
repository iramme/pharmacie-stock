from django import forms
from .models import Lot


class ReceptionLotForm(forms.ModelForm):
    class Meta:
        model = Lot
        fields = [
            'produit', 'fournisseur', 'emplacement',
            'numero_lot', 'date_reception', 'date_peremption',
            'quantite', 'prix_achat_unitaire',
        ]
        widgets = {
            'produit': forms.Select(attrs={'class': 'form-select'}),
            'fournisseur': forms.Select(attrs={'class': 'form-select'}),
            'emplacement': forms.Select(attrs={'class': 'form-select'}),
            'numero_lot': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ex: LOT-2026-045'}),
            'date_reception': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'date_peremption': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'quantite': forms.NumberInput(attrs={'class': 'form-control', 'min': 0}),
            'prix_achat_unitaire': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'min': 0}),
        }