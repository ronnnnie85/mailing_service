from django import forms
from django.forms import ModelForm

from mixins import StyleFormMixin
from mailing.models import Recipient, Message, MailingMessage


class RecipientForm(StyleFormMixin, ModelForm):
    class Meta:
        model = Recipient
        fields = ["email", "name", "comment"]
        widgets = {
            "comment": forms.Textarea(attrs={"class": "form-control", "rows": 3}),
        }


class MessageForm(StyleFormMixin, forms.ModelForm):
    class Meta:
        model = Message
        fields = ["subject", "body"]


class MailingForm(forms.ModelForm):
    class Meta:
        model = MailingMessage
        fields = ["start_datetime", "end_datetime", "message", "recipients", "status"]
        widgets = {
            "start_datetime": forms.DateTimeInput(
                attrs={"class": "form-control", "type": "datetime-local"}
            ),
            "end_datetime": forms.DateTimeInput(
                attrs={"class": "form-control", "type": "datetime-local"}
            ),
        }
