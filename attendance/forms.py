from django import forms
from academics.models import Subject
from .models import Attendance
class AttendanceFilterForm(forms.Form):
    subject=forms.ModelChoiceField(queryset=Subject.objects.none(),required=False)
    start_date=forms.DateField(required=False,widget=forms.DateInput(attrs={"type":"date"}))
    end_date=forms.DateField(required=False,widget=forms.DateInput(attrs={"type":"date"}))
    status=forms.ChoiceField(required=False,choices=[("","All statuses")]+Attendance.STATUSES)
    def __init__(self,*args,user=None,**kwargs):
        super().__init__(*args,**kwargs)
        if user:self.fields["subject"].queryset=Subject.objects.all() if user.profile.role=="Professor" else user.student_record.enrollments.values_list("subject",flat=True)
