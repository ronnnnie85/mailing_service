from django.forms import forms, ModelForm

from mailing.mixins import StyleFormMixin
from mailing.models import Recipient


class RecipientForm(StyleFormMixin, ModelForm):
    class Meta:
        model = Recipient
        fields = ["email", "name", "comment"]
        widgets = {
            "comment": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
        }