from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from accounts.models import Profile
from attendance.models import Attendance
from academics.models import Enrollment
from .models import Student
from .forms import StudentForm
def professor_required(view):
    from functools import wraps
    @wraps(view)
    def inner(request,*args,**kwargs):
        if not request.user.is_authenticated: return redirect("login")
        if not hasattr(request.user,"profile") or request.user.profile.role != Profile.PROFESSOR:
            from django.core.exceptions import PermissionDenied
            raise PermissionDenied
        return view(request,*args,**kwargs)
    return inner
@login_required
@professor_required
def student_list(request):
    qs = Student.objects.all().order_by("full_name")
    q=request.GET.get("q","")
    if q: qs=qs.filter(Q(full_name__icontains=q)|Q(student_id__icontains=q))
    for field in ["program","year_level","section","status"]:
        val=request.GET.get(field)
        if val: qs=qs.filter(**{field:val})
    page=Paginator(qs,10).get_page(request.GET.get("page"))
    return render(request,"students/list.html",{"page":page,"q":q})
@login_required
@professor_required
def student_create(request):
    form=StudentForm(request.POST or None,request.FILES or None)
    if request.method=="POST" and form.is_valid():
        obj=form.save(); messages.success(request,f"Student {obj.full_name} created. Initial password: ChangeMe123!"); return redirect("students:detail",pk=obj.pk)
    return render(request,"students/form.html",{"form":form,"title":"Add student"})
@login_required
@professor_required
def student_edit(request,pk):
    obj=get_object_or_404(Student,pk=pk); form=StudentForm(request.POST or None,request.FILES or None,instance=obj)
    if request.method=="POST" and form.is_valid(): form.save(); messages.success(request,"Student updated."); return redirect("students:detail",pk=obj.pk)
    return render(request,"students/form.html",{"form":form,"title":"Edit student"})
@login_required
@professor_required
def student_detail(request,pk):
    obj=get_object_or_404(Student.objects.prefetch_related("enrollments__subject"),pk=pk)
    enrollments=obj.enrollments.select_related("subject")
    stats=[]
    for e in enrollments:
        rows=Attendance.objects.filter(student=obj,subject=e.subject)
        total=rows.exclude(status="Excused").count()
        present=rows.filter(status="Present").count()
        stats.append((e.subject, round(present/total*100) if total else 0))
    return render(request,"students/detail.html",{"student":obj,"stats":stats})
@login_required
@professor_required
def student_delete(request,pk):
    obj=get_object_or_404(Student,pk=pk)
    if request.method=="POST": obj.delete(); messages.success(request,"Student deleted."); return redirect("students:list")
    return render(request,"students/confirm_delete.html",{"object":obj})
