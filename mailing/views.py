from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy
from django.views import View
from django.views.generic import ListView, CreateView, UpdateView, DeleteView, DetailView

from mailing.forms import RecipientForm
from mixins import OwnerRequiredMixin, OwnerOrManagerMixin
from mailing.models import MailingMessage, Recipient


class HomePageView(View):

    template_name = 'home.html'


    def get_context_data(self, **kwargs):
        context = {}
        all_count = MailingMessage.objects.all().count()
        active_count = MailingMessage.objects.filter(status='started').count()
        recipient_count = Recipient.objects.all().count()

        context['all_count'] = all_count
        context['active_count'] = active_count
        context['recipient_count'] = recipient_count

        return context


class RecipientListView(OwnerRequiredMixin, ListView):
    model = Recipient
    template_name = "mailing/recipient_list.html"
    context_object_name = "recipients"


class RecipientCreateView(LoginRequiredMixin, CreateView):
    model = Recipient
    form_class = RecipientForm
    template_name = "mailing/recipient_form.html"
    success_url = reverse_lazy("mailing:recipient_list")

    def form_valid(self, form):
        form.instance.owner = self.request.user
        return super().form_valid(form)


class RecipientUpdateView(OwnerOrManagerMixin, UpdateView):
    model = Recipient
    form_class = RecipientForm
    template_name = "mailing/recipient_form.html"
    success_url = reverse_lazy("mailing:recipient_list")


class RecipientDeleteView(OwnerOrManagerMixin, DeleteView):
    model = Recipient
    template_name = "mailing/recipient_confirm_delete.html"
    success_url = reverse_lazy("mailing:recipient_list")


class RecipientDetailView(OwnerRequiredMixin, DetailView):
    model = Recipient
    template_name = "mailing/recipient_detail.html"
    context_object_name = "recipient"
