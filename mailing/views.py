from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib import messages
from django.core.cache import cache
from django.shortcuts import get_object_or_404, render, redirect
from django.urls import reverse_lazy
from django.utils.decorators import method_decorator
from django.views import View
from django.views.decorators.cache import cache_page
from django.views.decorators.vary import vary_on_cookie
from django.views.generic import (
    ListView,
    CreateView,
    UpdateView,
    DeleteView,
    DetailView,
    TemplateView,
)

from mailing.forms import RecipientForm, MessageForm, MailingForm
from mailing.service import send_message
from mixins import OwnerRequiredMixin, OwnerOrManagerMixin
from mailing.models import MailingMessage, Recipient, Message, MailingAttempt
from users.models import CustomUser


CACHE_5MIN = 60 * 5
CACHE_2MIN = 60 * 2


@method_decorator(cache_page(CACHE_2MIN), name="dispatch")
class HomePageView(TemplateView):

    template_name = "home.html"

    def get_context_data(self, **kwargs):
        context = {}
        key = "home_counters_v1"
        data = cache.get(key)
        if not data:
            all_count = MailingMessage.objects.count()
            active_count = MailingMessage.objects.filter(status="started").count()
            recipient_count = Recipient.objects.count()
            data = (all_count, active_count, recipient_count)
            cache.set(key, data, 120)
        context["all_count"], context["active_count"], context["recipient_count"] = data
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


@method_decorator([vary_on_cookie, cache_page(CACHE_2MIN)], name="dispatch")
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
            form.fields["recipients"].queryset = Recipient.objects.filter(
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
            form.fields["recipients"].queryset = Recipient.objects.filter(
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


class MailingSendView(LoginRequiredMixin, View):
    model = MailingMessage
    template_name = "mailing/mailing_send.html"

    def post(self, request, pk):
        mailing = get_object_or_404(MailingMessage, pk=pk)

        if request.user != mailing.owner and not request.user.has_perm(
            "mailing.view_all_mailings"
        ):
            messages.error(request, "У вас нет прав для отправки этой рассылки")
            return redirect("mailing:mailing_list")

        try:
            result = send_message(mailing)
            if result["success"] > 0:
                messages.success(
                    request,
                    f"Рассылка отправлена! Успешно: {result['success']}/{result['total']}",
                )
            else:
                messages.error(
                    request, f"Ошибка отправки: {', '.join(result['errors'])}"
                )
        except Exception as e:
            messages.error(request, f"Ошибка при отправке: {str(e)}")

        return redirect("mailing:mailing_detail", pk=mailing.pk)


@method_decorator([vary_on_cookie, cache_page(CACHE_2MIN)], name="dispatch")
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

        return MailingAttempt.objects.filter(mailing=mailing).all()

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        mailing_id = self.kwargs.get("pk")
        context["mailing"] = get_object_or_404(MailingMessage, pk=mailing_id)
        return context


@method_decorator([vary_on_cookie, cache_page(CACHE_2MIN)], name="dispatch")
class StatisticsView(LoginRequiredMixin, View):
    def get(self, request):
        if request.user.has_perm("mailing.view_all_mailings"):
            mailings = MailingMessage.objects.all()
            clients = Recipient.objects.all()
            attempts = MailingAttempt.objects.all()
            users = CustomUser.objects.filter(is_staff=False)
        else:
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
