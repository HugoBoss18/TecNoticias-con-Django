# noticias/forms.py
from django import forms


class FormularioBusqueda(forms.Form):
    """Búsqueda del portal público. La envía portal.js por AJAX (GET)."""

    texto = forms.CharField(
        label="Buscar", required=False, max_length=100,
        widget=forms.TextInput(attrs={
            "type": "search", "class": "form-control", "placeholder": "Buscar noticias",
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
    offset = forms.IntegerField(required=False, min_value=0, widget=forms.HiddenInput)

    def clean(self):
        datos = super().clean()
        desde, hasta = datos.get("desde"), datos.get("hasta")
        if desde and hasta and hasta < desde:
            raise forms.ValidationError("La fecha final no puede ser anterior a la inicial.")
        return datos

    def hay_filtros(self):
        datos = self.cleaned_data
        return bool((datos.get("texto") or "").strip() or datos.get("desde") or datos.get("hasta"))
