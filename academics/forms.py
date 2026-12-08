from django import forms
from .models import Subject
class SubjectForm(forms.ModelForm):
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        for field in self.fields.values(): field.widget.attrs.setdefault("class","form-control")

    class Meta:
        model=Subject
        exclude=["professor","created_at"]
