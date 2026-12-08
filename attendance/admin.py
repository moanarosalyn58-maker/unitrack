from django.contrib import admin
from .models import Attendance
@admin.register(Attendance)
class AttendanceAdmin(admin.ModelAdmin):
    list_display=("date","student","subject","status","marked_by")
    list_filter=("date","subject","status")
    search_fields=("student__full_name","student__student_id","subject__subject_code")
