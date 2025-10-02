from django.urls import path

from users.views import UserCreateView, email_verification, UserDetailView, UserUpdateView

app_name = "users"

urlpatterns = [
    path("register/", UserCreateView.as_view(), name="register"),
    path("verify-email/<str:token>/", email_verification, name="verify_email"),
    path("profile/", UserDetailView.as_view(), name="profile"),
    path("profile/edit/", UserUpdateView.as_view(), name="profile_edit"),
]
