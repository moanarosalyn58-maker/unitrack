import uuid
from django.conf import settings
from django.db import models

class Subject(models.Model):
    PROGRAMS = [(x,x) for x in ["BSIT","BSHM","BEED","BSCRIM","BSBA","BSED","BSN","Other"]]
    YEARS = [(str(i),f"{i}th Year") for i in range(1,5)]
    SEMESTERS = [("1st","1st Semester"),("2nd","2nd Semester"),("Summer","Summer")]
    subject_code=models.CharField(max_length=20,unique=True)
    subject_name=models.CharField(max_length=160)
    description=models.TextField(blank=True)
    program=models.CharField(max_length=20,choices=PROGRAMS)
    year_level=models.CharField(max_length=1,choices=YEARS)
    section=models.CharField(max_length=20,blank=True)
    schedule=models.CharField(max_length=120,blank=True)
    room=models.CharField(max_length=40,blank=True)
    department=models.CharField(max_length=100,blank=True)
    semester=models.CharField(max_length=10,choices=SEMESTERS,default="1st")
    professor=models.ForeignKey(settings.AUTH_USER_MODEL,on_delete=models.CASCADE,related_name="subjects")
    invite_code=models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    created_at=models.DateTimeField(auto_now_add=True)
    def __str__(self): return f"{self.subject_code} — {self.subject_name}"

class Enrollment(models.Model):
    PENDING = "Pending"
    APPROVED = "Approved"
    REJECTED = "Rejected"
    STATUS_CHOICES = [(PENDING,"Pending"),(APPROVED,"Approved"),(REJECTED,"Rejected")]
    student=models.ForeignKey("students.Student",on_delete=models.CASCADE,related_name="enrollments")
    subject=models.ForeignKey(Subject,on_delete=models.CASCADE,related_name="enrollments")
    status=models.CharField(max_length=10,choices=STATUS_CHOICES,default=APPROVED)
    enrolled_at=models.DateTimeField(auto_now_add=True)
    class Meta:
        constraints=[models.UniqueConstraint(fields=["student","subject"],name="unique_student_subject")]
    def __str__(self): return f"{self.student} / {self.subject} ({self.status})"
