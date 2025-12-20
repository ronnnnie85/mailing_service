from django.contrib.auth.mixins import LoginRequiredMixin, UserPassesTestMixin
from django.core.exceptions import PermissionDenied
from django.forms import BooleanField


class OwnerRequiredMixin(LoginRequiredMixin):

    def get_queryset(self):
        qs = super().get_queryset()
        if self.request.user.has_perm(
            "mailing.view_all_recipients"
        ) or self.request.user.has_perm("mailing.view_all_mailings"):
            return qs
        return qs.filter(owner=self.request.user)


class OwnerOrManagerMixin(LoginRequiredMixin):

    def get_object(self, queryset=None):
        obj = super().get_object(queryset)
        if (
            obj.owner == self.request.user
            or self.request.user.has_perm("mailing.view_all_recipients")
            or self.request.user.has_perm("mailing.view_all_mailings")
        ):
            return obj

        raise PermissionDenied("У вас нет прав для доступа к этому объекту.")


class StyleFormMixin:
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field_name, field in self.fields.items():
            if isinstance(field, BooleanField):
                field.widget.attrs.update({"class": "form-check-input"})
            else:
                field.widget.attrs.update({"class": "form-control"})


class ManagerRequiredMixin(UserPassesTestMixin):

    def test_func(self):
        return self.request.user.has_perm(
            "mailing.view_all_clients"
        ) or self.request.user.has_perm("mailing.view_all_mailings")

    def handle_no_permission(self):
        from django.contrib import messages

        messages.error(self.request, "У вас нет прав для выполнения этого действия.")
        from django.shortcuts import redirect

        return redirect("mailing:index")
