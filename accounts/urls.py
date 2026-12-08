
from django.urls import path

from .views import (
    UniTrackLoginView,
    change_password,
    logout_view,
    signup,
    professor_signup,
)

app_name = "accounts"

urlpatterns = [
    path("login/", UniTrackLoginView.as_view(), name="login"),
    path("signup/", signup, name="signup"),
    path(
        "professor-signup/",
        professor_signup,
        name="professor_signup"
    ),
    path("logout/", logout_view, name="logout"),
    path("password/", change_password, name="change_password"),
]
