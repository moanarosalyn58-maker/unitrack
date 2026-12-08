from datetime import date,timedelta
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db.models import Count
from django.shortcuts import render,get_object_or_404
from accounts.models import Profile
from students.models import Student
from academics.models import Subject,Enrollment
from attendance.models import Attendance
@login_required
def home(request):
    if not hasattr(request.user,"profile"):raise PermissionDenied
    if request.user.profile.role=="Professor":
        today=date.today(); total=Student.objects.count(); subjects=Subject.objects.count()
        today_q=Attendance.objects.filter(date=today)
        recent=Attendance.objects.select_related("student","subject")[:10]
        low=[]
        for e in Enrollment.objects.select_related("student","subject"):
            q=Attendance.objects.filter(student=e.student,subject=e.subject).exclude(status="Excused")
            n=q.count(); rate=round(q.filter(status="Present").count()*100/n) if n else 100
            if rate<75:low.append((e.student,e.subject,rate))
        daily=[]
        for i in range(6,-1,-1):
            d=today-timedelta(days=i);q=Attendance.objects.filter(date=d).exclude(status="Excused");daily.append({"day":d.strftime("%a"),"present":q.filter(status="Present").count(),"absent":q.filter(status="Absent").count(),"late":q.filter(status="Late").count()})
        context={"total_students":total,"total_subjects":subjects,"present":today_q.filter(status="Present").count(),"absent":today_q.filter(status="Absent").count(),"late":today_q.filter(status="Late").count(),"recent":recent,"low":low,"daily":daily}
        return render(request,"dashboard/professor.html",context)
    student=get_object_or_404(Student,user=request.user)
    enrollments=Enrollment.objects.filter(student=student,status=Enrollment.APPROVED).select_related("subject")
    stats=[]
    for e in enrollments:
        q=Attendance.objects.filter(student=student,subject=e.subject).exclude(status="Excused");n=q.count()
        stats.append({"subject":e.subject,"total":n,"present":q.filter(status="Present").count(),"absent":q.filter(status="Absent").count(),"late":q.filter(status="Late").count(),"rate":round(q.filter(status="Present").count()*100/n) if n else 0})
    records=Attendance.objects.filter(student=student).select_related("subject")[:7]
    total=sum(x["total"] for x in stats);present=sum(x["present"] for x in stats)
    return render(request,"dashboard/student.html",{"student":student,"stats":stats,"records":records,"overall":round(present*100/total) if total else 0,"total":total,"present":present,"absent":sum(x["absent"] for x in stats),"late":sum(x["late"] for x in stats)})
