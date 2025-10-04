from django.contrib import admin

from .models import Recipient, MailingMessage, MailingAttempt, Message


@admin.register(Recipient)
class RecipientAdmin(admin.ModelAdmin):
    list_display = ["email", "name", "owner", "comment"]
    list_filter = ["owner"]
    search_fields = ["email", "name"]

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        if request.user.has_perm("mailing.view_all_recipients"):
            return qs
        return qs.filter(owner=request.user)

    def save_model(self, request, obj, form, change):
        if not obj.owner_id:
            obj.owner = request.user
        super().save_model(request, obj, form, change)


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ["subject", "owner"]
    list_filter = ["owner"]
    search_fields = ["subject", "body"]

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        if request.user.has_perm("mailing.view_all_mailings"):
            return qs
        return qs.filter(owner=request.user)

    def save_model(self, request, obj, form, change):
        if not obj.owner_id:
            obj.owner = request.user
        super().save_model(request, obj, form, change)


@admin.register(MailingMessage)
class MailingMessageAdmin(admin.ModelAdmin):
    list_display = ["id", "start_datetime", "end_datetime", "status", "owner"]
    list_filter = ["status", "owner", "start_datetime"]

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        if request.user.has_perm("mailing.view_all_mailings"):
            return qs
        return qs.filter(owner=request.user)

    def save_model(self, request, obj, form, change):
        if not obj.owner_id:
            obj.owner = request.user
        super().save_model(request, obj, form, change)


@admin.register(MailingAttempt)
class MailingAttemptAdmin(admin.ModelAdmin):
    list_display = ["mailing", "recipient", "attempt_datetime", "status"]
    list_filter = ["status", "attempt_datetime"]
    readonly_fields = ["attempt_datetime", "status", "server_response", "mailing", "recipient"]

    def get_queryset(self, request):
        qs = super().get_queryset(request)
        if request.user.has_perm("mailing.view_all_mailings"):
            return qs
        return qs.filter(mailing__owner=request.user)

