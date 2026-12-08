from django.contrib import admin
from .models import Student
@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ("student_id","full_name","program","year_level","section","status")
    search_fields = ("student_id","full_name","email")
    list_filter = ("program","year_level","status")
