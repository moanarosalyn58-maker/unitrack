
from django import forms
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.db import transaction

from .models import Profile
from students.models import Student

User = get_user_model()


class UniTrackLoginForm(AuthenticationForm):
    username = forms.CharField(
        widget=forms.TextInput(attrs={
            "class": "form-control",
            "placeholder": "Username or student ID"
        })
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            "class": "form-control",
            "placeholder": "Password"
        })
    )


class StudentSignUpForm(forms.Form):
    student_id = forms.CharField(
        max_length=30,
        label="Student ID",
        widget=forms.TextInput(attrs={"class": "form-control"})
    )
    full_name = forms.CharField(
        max_length=160,
        label="Full name",
        widget=forms.TextInput(attrs={"class": "form-control"})
    )
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={"class": "form-control"})
    )
    program = forms.ChoiceField(
        choices=Student.PROGRAMS,
        widget=forms.Select(attrs={"class": "form-select"})
    )
    year_level = forms.ChoiceField(
        choices=Student.YEARS,
        label="Year level",
        widget=forms.Select(attrs={"class": "form-select"})
    )
    section = forms.CharField(
        max_length=20,
        widget=forms.TextInput(attrs={"class": "form-control"})
    )
    password1 = forms.CharField(
        label="Password",
        widget=forms.PasswordInput(attrs={"class": "form-control"})
    )
    password2 = forms.CharField(
        label="Confirm password",
        widget=forms.PasswordInput(attrs={"class": "form-control"})
    )

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()

        if not email.endswith("@evsu.edu.ph"):
            raise ValidationError(
                "Please use your official @evsu.edu.ph email address."
            )

        if User.objects.filter(email__iexact=email).exists():
            raise ValidationError("This email is already registered.")

        return email

    def clean_student_id(self):
        student_id = self.cleaned_data["student_id"].strip()

        if (
            Student.objects.filter(student_id__iexact=student_id).exists()
            or User.objects.filter(username__iexact=student_id).exists()
        ):
            raise ValidationError(
                "This student ID is already registered."
            )

        return student_id

    def clean(self):
        cleaned = super().clean()

        if (
            cleaned.get("password1")
            and cleaned.get("password2")
            and cleaned["password1"] != cleaned["password2"]
        ):
            self.add_error("password2", "The passwords do not match.")

        return cleaned

    @transaction.atomic
    def save(self):
        data = self.cleaned_data

        user = User.objects.create_user(
            username=data["student_id"],
            email=data["email"],
            password=data["password1"],
            first_name=data["full_name"].strip(),
        )

        Profile.objects.update_or_create(
            user=user,
            defaults={"role": Profile.STUDENT}
        )

        Student.objects.create(
            user=user,
            student_id=data["student_id"],
            full_name=data["full_name"].strip(),
            email=data["email"],
            program=data["program"],
            year_level=data["year_level"],
            section=data["section"].strip(),
        )

        return user


class ProfessorSignUpForm(forms.Form):
    full_name = forms.CharField(
        max_length=160,
        label="Full name",
        widget=forms.TextInput(attrs={"class": "form-control"})
    )
    username = forms.CharField(
        max_length=150,
        label="Username",
        widget=forms.TextInput(attrs={"class": "form-control"})
    )
    email = forms.EmailField(
        label="School email",
        widget=forms.EmailInput(attrs={
            "class": "form-control",
            "placeholder": "name@evsu.edu.ph"
        })
    )
    password1 = forms.CharField(
        label="Password",
        widget=forms.PasswordInput(attrs={"class": "form-control"})
    )
    password2 = forms.CharField(
        label="Confirm password",
        widget=forms.PasswordInput(attrs={"class": "form-control"})
    )

    def clean_username(self):
        username = self.cleaned_data["username"].strip()

        if User.objects.filter(username__iexact=username).exists():
            raise ValidationError("This username is already taken.")

        return username

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()

        if not email.endswith("@evsu.edu.ph"):
            raise ValidationError(
                "Please use your official @evsu.edu.ph email address."
            )

        if User.objects.filter(email__iexact=email).exists():
            raise ValidationError("This email is already registered.")

        return email

    def clean(self):
        cleaned = super().clean()

        if (
            cleaned.get("password1")
            and cleaned.get("password2")
            and cleaned["password1"] != cleaned["password2"]
        ):
            self.add_error("password2", "The passwords do not match.")

        return cleaned

    @transaction.atomic
    def save(self):
        data = self.cleaned_data

        user = User.objects.create_user(
            username=data["username"],
            email=data["email"],
            password=data["password1"],
            first_name=data["full_name"].strip(),
            is_active=False,
        )

        Profile.objects.update_or_create(
            user=user,
            defaults={"role": Profile.PROFESSOR}
        )

        return user
