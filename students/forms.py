from django import forms
from django.contrib.auth import get_user_model
from django.db import transaction
from .models import Student
from accounts.models import Profile
User = get_user_model()
class StudentForm(forms.ModelForm):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        for field in self.fields.values():
            field.widget.attrs.setdefault("class","form-control")

    class Meta:
        model = Student
        exclude = ["user","created_at"]
        widgets = {"date_of_birth": forms.DateInput(attrs={"type":"date"}), "address": forms.Textarea(attrs={"rows":3})}
    @transaction.atomic
    def save(self, commit=True):
        obj = super().save(commit=False)
        if not obj.user_id:
            username = obj.student_id
            if User.objects.filter(username=username).exists():
                raise forms.ValidationError("A user with this Student ID already exists.")
            user = User.objects.create_user(username=username, email=obj.email, first_name=obj.full_name.split()[0], last_name=" ".join(obj.full_name.split()[1:]), password="ChangeMe123!")
            Profile.objects.update_or_create(user=user, defaults={"role": Profile.STUDENT, "phone": obj.phone})
            obj.user = user
        if commit: obj.save()
        return obj
