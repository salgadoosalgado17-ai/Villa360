from django import forms
from .models import visitantes 
class VisitanteForm(forms.ModelForm):
    class Meta:
        model = visitantes
        fields = ['nombre', 'correo']