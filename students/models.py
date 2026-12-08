from django.conf import settings
from django.db import models
class Student(models.Model):
    PROGRAMS = [(x,x) for x in ["BSIT","BSHM","BEED","BSCRIM","BSBA","BSED","BSN","Other"]]
    YEARS = [(str(i), f"{i}{'st' if i==1 else 'nd' if i==2 else 'rd' if i==3 else 'th'} Year") for i in range(1,5)]
    STATUSES = [("Active","Active"),("Inactive","Inactive"),("Graduated","Graduated")]
    GENDERS = [("Female","Female"),("Male","Male"),("Other","Other"),("Prefer not to say","Prefer not to say")]
    user = models.OneToOneField(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="student_record")
    student_id = models.CharField(max_length=30, unique=True)
    full_name = models.CharField(max_length=160)
    email = models.EmailField()
    program = models.CharField(max_length=20, choices=PROGRAMS)
    year_level = models.CharField(max_length=1, choices=YEARS)
    section = models.CharField(max_length=20)
    gender = models.CharField(max_length=24, choices=GENDERS, blank=True)
    date_of_birth = models.DateField(null=True, blank=True)
    phone = models.CharField(max_length=30, blank=True)
    address = models.TextField(blank=True)
    status = models.CharField(max_length=12, choices=STATUSES, default="Active")
    profile_photo = models.ImageField(upload_to="students/", blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    def __str__(self): return f"{self.full_name} ({self.student_id})"
