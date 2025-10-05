import hashlib

from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.core.mail import send_mail
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse_lazy, reverse
from django.utils.crypto import get_random_string
from django.views.generic import CreateView, DetailView, UpdateView

from config import settings
from users.forms import UserRegisterForm, UserDetailForm
from users.models import CustomUser


class UserCreateView(CreateView):
    model = CustomUser
    form_class = UserRegisterForm
    success_url = reverse_lazy("users:login")
    template_name = "users/register.html"

    def form_valid(self, form):
        user = form.save()
        user.is_active = False
        token = get_random_string(50)
        user.token = hashlib.sha256(token.encode()).hexdigest()
        user.save()

        url = self.request.build_absolute_uri(
            reverse_lazy("users:verify_email", kwargs={"token": token})
        )

        send_mail(
            subject="Подтверждение электронной почты",
            message=f"Для подтверждения почты перейдите по ссылке {url}",
            from_email=settings.EMAIL_HOST_USER,
            recipient_list=[user.email],
        )
        messages.info(
            self.request,
            "На ваш email отправлено письмо с подтверждением. "
            "Пожалуйста, проверьте почту и перейдите по ссылке для активации аккаунта.",
        )
        return super().form_valid(form)


def email_verification(request, token):
    token_hash = hashlib.sha256(token.encode()).hexdigest()
    try:
        user = CustomUser.objects.get(token=token_hash, is_active=False)
        user.is_active = True
        user.token = None
        user.save()

        messages.success(
            request, "Email успешно подтвержден! Теперь вы можете войти в систему."
        )

    except CustomUser.DoesNotExist:
        messages.error(request, "Неверная или устаревшая ссылка подтверждения.")

    return redirect(reverse("users:login"))


class UserDetailView(LoginRequiredMixin, DetailView):
    model = CustomUser
    template_name = "users/profile.html"
    context_object_name = "user"

    def get_object(self):
        return self.request.user


class UserUpdateView(LoginRequiredMixin, UpdateView):
    model = CustomUser
    form_class = UserDetailForm
    template_name = "users/update.html"
    success_url = reverse_lazy("users:profile")

    def get_object(self):
        return self.request.user

    def form_valid(self, form):
        messages.success(self.request, "Профиль успешно обновлен!")
        return super().form_valid(form)
