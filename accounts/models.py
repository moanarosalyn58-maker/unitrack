from django.conf import settings
from django.db import models
class Profile(models.Model):
    PROFESSOR = "Professor"
    STUDENT = "Student"
    ROLE_CHOICES = [(PROFESSOR, "Professor"), (STUDENT, "Student")]
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="profile")
    role = models.CharField(max_length=12, choices=ROLE_CHOICES, default=STUDENT)
    phone = models.CharField(max_length=30, blank=True)
    profile_photo = models.ImageField(upload_to="profiles/", blank=True, null=True)
    def __str__(self): return f"{self.user.username} ({self.role})"
