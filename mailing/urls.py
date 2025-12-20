from django.urls import path

from .views import (
    HomePageView,
    RecipientCreateView,
    RecipientListView,
    RecipientUpdateView,
    RecipientDeleteView,
    RecipientDetailView,
    MessageListView,
    MessageCreateView,
    MessageUpdateView,
    MessageDeleteView,
    MailingListView,
    MailingDetailView,
    MailingCreateView,
    MailingUpdateView,
    MailingDeleteView,
    MailingAttemptListView,
    StatisticsView,
    MailingSendView,
)

app_name = "mailing"

urlpatterns = [
    path("", HomePageView.as_view(), name="index"),
    path("recipients/create/", RecipientCreateView.as_view(), name="recipient_create"),
    path("recipients/", RecipientListView.as_view(), name="recipient_list"),
    path(
        "recipients/<int:pk>/edit/",
        RecipientUpdateView.as_view(),
        name="recipient_edit",
    ),
    path(
        "recipients/<int:pk>/delete/",
        RecipientDeleteView.as_view(),
        name="recipient_delete",
    ),
    path(
        "recipients/<int:pk>/", RecipientDetailView.as_view(), name="recipient_detail"
    ),
    path("messages/", MessageListView.as_view(), name="message_list"),
    path("messages/create/", MessageCreateView.as_view(), name="message_create"),
    path("messages/<int:pk>/edit/", MessageUpdateView.as_view(), name="message_edit"),
    path(
        "messages/<int:pk>/delete/", MessageDeleteView.as_view(), name="message_delete"
    ),
    path("mailing/", MailingListView.as_view(), name="mailing_list"),
    path("mailing/<int:pk>/", MailingDetailView.as_view(), name="mailing_detail"),
    path("mailing/create/", MailingCreateView.as_view(), name="mailing_create"),
    path("mailing/<int:pk>/edit/", MailingUpdateView.as_view(), name="mailing_edit"),
    path(
        "mailing/<int:pk>/delete/", MailingDeleteView.as_view(), name="mailing_delete"
    ),
    path("mailing/<int:pk>/send/", MailingSendView.as_view(), name="mailing_send"),
    path(
        "mailing/<int:pk>/attempts/",
        MailingAttemptListView.as_view(),
        name="mailing_attempts",
    ),
    path("statistics/", StatisticsView.as_view(), name="statistics"),
]
