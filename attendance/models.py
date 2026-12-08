from django.conf import settings
from django.db import models
class Attendance(models.Model):
    STATUSES=[("Present","Present"),("Absent","Absent"),("Late","Late"),("Excused","Excused")]
    student=models.ForeignKey("students.Student",on_delete=models.CASCADE,related_name="attendance")
    subject=models.ForeignKey("academics.Subject",on_delete=models.CASCADE,related_name="attendance")
    date=models.DateField()
    status=models.CharField(max_length=10,choices=STATUSES)
    remarks=models.CharField(max_length=255,blank=True)
    marked_by=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.SET_NULL,null=True,related_name="marked_attendance")
    created_at=models.DateTimeField(auto_now_add=True)
    updated_at=models.DateTimeField(auto_now=True)
    class Meta:
        constraints=[models.UniqueConstraint(fields=["student","subject","date"],name="unique_student_subject_date")]
        ordering=["-date","student__full_name"]
    def __str__(self):return f"{self.student} {self.subject} {self.date}: {self.status}"
