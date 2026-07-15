from django.urls import path

from . import views

urlpatterns = [
    path("sign-up/", views.sign_up, name="api-sign-up"),
    path("sign-in/", views.sign_in, name="api-sign-in"),
    path("sign-out/", views.sign_out, name="api-sign-out"),
    path("profile/", views.profile_detail, name="api-profile"),
    path("profile/password/", views.profile_password, name="api-profile-password"),
    path("profile/avatar/", views.profile_avatar, name="api-profile-avatar"),
    path("account/", views.account_detail, name="api-profile"),
]
