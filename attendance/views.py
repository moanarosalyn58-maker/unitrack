import csv
from datetime import date
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.http import HttpResponse
from django.shortcuts import get_object_or_404,redirect,render
from django.utils.dateparse import parse_date
from django.core.exceptions import PermissionDenied
from accounts.models import Profile
from academics.models import Subject,Enrollment
from students.models import Student
from .models import Attendance
@login_required
def mark_attendance(request):
    if request.user.profile.role!="Professor":raise PermissionDenied
    subjects=Subject.objects.filter(professor=request.user)
    subject_id=request.GET.get("subject") or request.POST.get("subject")
    day=request.GET.get("date") or request.POST.get("date") or date.today().isoformat()
    subject=get_object_or_404(Subject,pk=subject_id,professor=request.user) if subject_id else None
    enrolled=Student.objects.filter(enrollments__subject=subject,enrollments__status=Enrollment.APPROVED).order_by("full_name") if subject else Student.objects.none()
    existing={a.student_id:a for a in Attendance.objects.filter(subject=subject,date=day)} if subject else {}
    if request.method=="POST" and subject:
        for student in enrolled:
            status=request.POST.get(f"status_{student.pk}")
            if status in dict(Attendance.STATUSES):
                Attendance.objects.update_or_create(student=student,subject=subject,date=day,defaults={"status":status,"remarks":request.POST.get(f"remarks_{student.pk}",""),"marked_by":request.user})
        messages.success(request,"Attendance saved for the selected class.")
        return redirect(f"{request.path}?subject={subject.pk}&date={day}")
    return render(request,"attendance/mark.html",{"subjects":subjects,"subject":subject,"day":day,"students":enrolled,"existing":existing,"statuses":Attendance.STATUSES})
@login_required
def history(request):
    if request.user.profile.role=="Professor":qs=Attendance.objects.filter(subject__professor=request.user).select_related("student","subject","marked_by")
    else:
        student=get_object_or_404(Student,user=request.user)
        qs=Attendance.objects.filter(student=student).select_related("subject")
    if request.GET.get("subject"):qs=qs.filter(subject_id=request.GET["subject"])
    if request.GET.get("status"):qs=qs.filter(status=request.GET["status"])
    start=parse_date(request.GET.get("start","") or "");end=parse_date(request.GET.get("end","") or "")
    if start:qs=qs.filter(date__gte=start)
    if end:qs=qs.filter(date__lte=end)
    if request.GET.get("q"):qs=qs.filter(subject__subject_name__icontains=request.GET["q"])
    return render(request,"attendance/history.html",{"page":Paginator(qs,20).get_page(request.GET.get("page")),"subjects":Subject.objects.filter(professor=request.user) if request.user.profile.role=="Professor" else Subject.objects.filter(enrollments__student__user=request.user),"query":request.GET})
@login_required
def report(request):
    if request.user.profile.role!="Professor":raise PermissionDenied
    rows=[]
    for e in Enrollment.objects.filter(subject__professor=request.user,status=Enrollment.APPROVED).select_related("student","subject"):
        qs=Attendance.objects.filter(student=e.student,subject=e.subject).exclude(status="Excused")
        total=qs.count(); present=qs.filter(status="Present").count()
        rows.append({"student":e.student,"subject":e.subject,"total":total,"rate":round(present*100/total) if total else 0})
    return render(request,"attendance/report.html",{"rows":rows})
@login_required
def export_csv(request):
    if request.user.profile.role!="Professor":raise PermissionDenied
    qs=Attendance.objects.filter(subject__professor=request.user).select_related("student","subject")
    if request.GET.get("subject"):qs=qs.filter(subject_id=request.GET["subject"])
    start=parse_date(request.GET.get("start","") or "");end=parse_date(request.GET.get("end","") or "")
    if start:qs=qs.filter(date__gte=start)
    if end:qs=qs.filter(date__lte=end)
    response=HttpResponse(content_type="text/csv");response["Content-Disposition"]='attachment; filename="unitrack-attendance.csv"'
    writer=csv.writer(response);writer.writerow(["Date","Student ID","Student","Subject Code","Subject","Status","Remarks"])
    for a in qs:writer.writerow([a.date,a.student.student_id,a.student.full_name,a.subject.subject_code,a.subject.subject_name,a.status,a.remarks])
    return response
@login_required
def edit_record(request,pk):
    if request.user.profile.role!="Professor":raise PermissionDenied
    obj=get_object_or_404(Attendance,pk=pk,subject__professor=request.user)
    if request.method=="POST":
        status=request.POST.get("status")
        if status in dict(Attendance.STATUSES):
            obj.status=status;obj.remarks=request.POST.get("remarks","");obj.save();messages.success(request,"Record updated.");return redirect("attendance:history")
    return render(request,"attendance/edit.html",{"record":obj,"statuses":Attendance.STATUSES})
@login_required
def delete_record(request,pk):
    if request.user.profile.role!="Professor":raise PermissionDenied
    obj=get_object_or_404(Attendance,pk=pk,subject__professor=request.user)
    if request.method=="POST":obj.delete();messages.success(request,"Attendance record deleted.")
    return redirect("attendance:history")
