from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import get_object_or_404, render
from django.urls import reverse_lazy
from django.views import View
from django.views.generic import ListView, CreateView, UpdateView, DeleteView, DetailView

from mailing.forms import RecipientForm, MessageForm, MailingForm
from mixins import OwnerRequiredMixin, OwnerOrManagerMixin
from mailing.models import MailingMessage, Recipient, Message, MailingAttempt
from users.models import CustomUser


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


class MessageListView(OwnerRequiredMixin, ListView):
    model = Message
    template_name = "mailing/message_list.html"
    context_object_name = "messages"


class MessageCreateView(LoginRequiredMixin, CreateView):
    model = Message
    form_class = MessageForm
    template_name = "mailing/message_form.html"
    success_url = reverse_lazy("mailing:message_list")

    def form_valid(self, form):
        form.instance.owner = self.request.user
        return super().form_valid(form)


class MessageUpdateView(OwnerOrManagerMixin, UpdateView):
    model = Message
    form_class = MessageForm
    template_name = "mailing/message_form.html"
    success_url = reverse_lazy("mailing:message_list")


class MessageDeleteView(OwnerOrManagerMixin, DeleteView):
    model = Message
    template_name = "mailing/message_confirm_delete.html"
    success_url = reverse_lazy("mailing:message_list")


class MailingListView(OwnerRequiredMixin, ListView):
    model = MailingMessage
    template_name = "mailing/mailing_list.html"
    context_object_name = "mailing_list"


class MailingDetailView(OwnerOrManagerMixin, DetailView):
    model = MailingMessage
    template_name = "mailing/mailing_detail.html"

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["attempts"] = MailingAttempt.objects.filter(mailing=self.object)
        return context


class MailingCreateView(LoginRequiredMixin, CreateView):
    model = MailingMessage
    form_class = MailingForm
    template_name = "mailing/mailing_form.html"
    success_url = reverse_lazy("mailing:mailing_list")

    def form_valid(self, form):
        form.instance.owner = self.request.user
        return super().form_valid(form)

    def get_form(self, form_class=None):
        form = super().get_form(form_class)

        if not self.request.user.has_perm("mailing.view_all_recipients"):
            form.fields["clients"].queryset = Recipient.objects.filter(
                owner=self.request.user
            )
            form.fields["message"].queryset = Message.objects.filter(
                owner=self.request.user
            )
        return form


class MailingUpdateView(OwnerOrManagerMixin, UpdateView):
    model = MailingMessage
    form_class = MailingForm
    template_name = "mailing/mailing_form.html"
    success_url = reverse_lazy("mailing:mailing_list")

    def get_form(self, form_class=None):
        form = super().get_form(form_class)

        if not self.request.user.has_perm("mailing.view_all_recipients"):
            form.fields["clients"].queryset = Recipient.objects.filter(
                owner=self.request.user
            )
            form.fields["message"].queryset = Message.objects.filter(
                owner=self.request.user
            )
        return form


class MailingDeleteView(OwnerOrManagerMixin, DeleteView):
    model = MailingMessage
    template_name = "mailing/mailing_confirm_delete.html"
    success_url = reverse_lazy("mailing:mailing_list")


class MailingAttemptListView(LoginRequiredMixin, ListView):
    model = MailingAttempt
    template_name = "mailing/mailing_attempt_list.html"
    context_object_name = "attempts"

    def get_queryset(self):
        mailing_id = self.kwargs.get("pk")
        mailing = get_object_or_404(MailingMessage, pk=mailing_id)

        if self.request.user != mailing.owner and not self.request.user.has_perm(
            "mailing.view_all_mailings"
        ):
            return MailingAttempt.objects.none()

        return MailingAttempt.objects.filter(mailing=mailing).select_related("recipient")

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        mailing_id = self.kwargs.get("pk")
        context["mailing"] = get_object_or_404(MailingMessage, pk=mailing_id)
        return context


class StatisticsView(LoginRequiredMixin, View):
    def get(self, request):
        if request.user.has_perm("mailing.view_all_mailings"):
            # Статистика для менеджера
            mailings = MailingMessage.objects.all()
            clients = Recipient.objects.all()
            attempts = MailingAttempt.objects.all()
            users = CustomUser.objects.filter(is_staff=False)
        else:
            # Статистика для пользователя
            mailings = MailingMessage.objects.filter(owner=request.user)
            clients = Recipient.objects.filter(owner=request.user)
            attempts = MailingAttempt.objects.filter(mailing__owner=request.user)
            users = CustomUser.objects.none()

        context = {
            "total_mailings": mailings.count(),
            "active_mailings": mailings.filter(status="started").count(),
            "completed_mailings": mailings.filter(status="completed").count(),
            "total_clients": clients.count(),
            "successful_attempts": attempts.filter(status="success").count(),
            "failed_attempts": attempts.filter(status="failed").count(),
            "total_users": (
                users.count()
                if request.user.has_perm("mailing.view_all_mailings")
                else 0
            ),
        }
        return render(request, "mailing/statistics.html", context)