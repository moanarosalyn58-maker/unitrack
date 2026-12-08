
from django.contrib.auth import login, logout, update_session_auth_hash
from django.contrib.auth.views import LoginView
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.shortcuts import redirect, render
from django.urls import reverse
from django.contrib.auth.forms import PasswordChangeForm

from .forms import (
    UniTrackLoginForm,
    StudentSignUpForm,
    ProfessorSignUpForm,
)

from academics.models import Subject, Enrollment


class UniTrackLoginView(LoginView):
    template_name = "accounts/login.html"
    authentication_form = UniTrackLoginForm
    redirect_authenticated_user = True

    def get_success_url(self):
        return reverse("dashboard:home")


def signup(request):
    if request.user.is_authenticated:
        return redirect("dashboard:home")

    form = StudentSignUpForm(request.POST or None)

    if request.method == "POST" and form.is_valid():
        user = form.save()

        invite = request.GET.get("invite") or request.POST.get("invite")

        if invite:
            subject = Subject.objects.filter(
                invite_code=invite
            ).first()

            if subject:
                student = user.student_record

                Enrollment.objects.get_or_create(
                    student=student,
                    subject=subject,
                    defaults={"status": Enrollment.PENDING},
                )

        login(request, user)

        messages.success(
            request,
            "Your student account has been created. "
            "Your class request is waiting for professor approval."
            if invite else
            "Your student account has been created. Welcome to UniTrack!"
        )

        return redirect("dashboard:home")

    return render(
        request,
        "accounts/signup.html",
        {
            "form": form,
            "invite": request.GET.get("invite", "")
        }
    )


def professor_signup(request):
    if request.user.is_authenticated:
        return redirect("dashboard:home")

    form = ProfessorSignUpForm(request.POST or None)

    if request.method == "POST" and form.is_valid():
        form.save()

        messages.success(
            request,
            "Your professor registration has been submitted. "
            "Please wait for administrator approval before logging in."
        )

        return redirect("accounts:login")

    return render(
        request,
        "accounts/professor_signup.html",
        {"form": form}
    )


@login_required
def change_password(request):
    form = PasswordChangeForm(
        request.user,
        request.POST or None
    )

    if request.method == "POST" and form.is_valid():
        user = form.save()
        update_session_auth_hash(request, user)

        messages.success(request, "Your password was changed.")

        return redirect("dashboard:home")

    return render(
        request,
        "accounts/change_password.html",
        {"form": form}
    )


@login_required
def logout_view(request):
    logout(request)
    messages.success(request, "You have been signed out.")
    return redirect("/accounts/login/")
