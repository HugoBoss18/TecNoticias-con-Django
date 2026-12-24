# panel/forms.py
from django import forms


class FormularioFiltro(forms.Form):
    """Filtros de la lista de noticias. Lo envía panel.js por AJAX (GET)."""

    ESTADOS = [("", "Todas"), ("1", "Publicadas"), ("0", "Borradores")]

    texto = forms.CharField(
        label="Buscar", required=False, max_length=100,
        widget=forms.TextInput(attrs={
            "type": "search", "class": "form-control",
            "placeholder": "Título, introducción o número",
        }),
    )
    desde = forms.DateField(
        label="Desde", required=False,
        widget=forms.DateInput(attrs={"type": "date", "class": "form-control"}),
    )
    hasta = forms.DateField(
        label="Hasta", required=False,
        widget=forms.DateInput(attrs={"type": "date", "class": "form-control"}),
    )
    estado = forms.ChoiceField(
        label="Estado", choices=ESTADOS, required=False,
        widget=forms.Select(attrs={"class": "form-select"}),
    )
    offset = forms.IntegerField(required=False, min_value=0, widget=forms.HiddenInput)

    def clean(self):
        datos = super().clean()
        desde, hasta = datos.get("desde"), datos.get("hasta")
        if desde and hasta and hasta < desde:
            raise forms.ValidationError("La fecha final no puede ser anterior a la inicial.")
        return datos
