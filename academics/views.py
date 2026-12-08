from functools import wraps
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from accounts.models import Profile
from students.models import Student
from .models import Subject, Enrollment
from .forms import SubjectForm

def prof(view):
    @wraps(view)
    def inner(request, *args, **kwargs):
        if not request.user.is_authenticated:
            return redirect("accounts:login")
        if not hasattr(request.user, "profile") or request.user.profile.role != Profile.PROFESSOR:
            raise PermissionDenied
        return view(request, *args, **kwargs)
    return inner

@login_required
@prof
def subject_list(request):
    qs=Subject.objects.filter(professor=request.user).order_by("subject_code")
    q=request.GET.get("q","")
    if q: qs=qs.filter(Q(subject_code__icontains=q)|Q(subject_name__icontains=q))
    return render(request,"academics/list.html",{"page":Paginator(qs,10).get_page(request.GET.get("page")),"q":q})

@login_required
@prof
def subject_create(request):
    form=SubjectForm(request.POST or None)
    if request.method=="POST" and form.is_valid():
        s=form.save(commit=False); s.professor=request.user; s.save()
        messages.success(request,"Class created. Share its invitation link with your students.")
        return redirect("academics:detail",pk=s.pk)
    return render(request,"academics/form.html",{"form":form,"title":"Add subject"})

@login_required
@prof
def subject_edit(request,pk):
    s=get_object_or_404(Subject,pk=pk,professor=request.user)
    form=SubjectForm(request.POST or None,instance=s)
    if request.method=="POST" and form.is_valid():
        form.save(); messages.success(request,"Subject updated.")
        return redirect("academics:detail",pk=s.pk)
    return render(request,"academics/form.html",{"form":form,"title":"Edit subject"})

@login_required
@prof
def subject_detail(request,pk):
    s=get_object_or_404(Subject,pk=pk,professor=request.user)
    enrollments=Enrollment.objects.filter(subject=s,status=Enrollment.APPROVED).select_related("student").order_by("student__full_name")
    pending=Enrollment.objects.filter(subject=s,status=Enrollment.PENDING).select_related("student").order_by("enrolled_at")
    return render(request,"academics/detail.html",{
        "subject":s,"students":[e.student for e in enrollments],
        "pending":pending,
        "invite_url":request.build_absolute_uri(reverse("academics:join",kwargs={"code":s.invite_code})),
    })

@login_required
@prof
def enrollment_decision(request,pk,enrollment_id):
    s=get_object_or_404(Subject,pk=pk,professor=request.user)
    e=get_object_or_404(Enrollment,pk=enrollment_id,subject=s,status=Enrollment.PENDING)
    if request.method=="POST":
        action=request.POST.get("action")
        if action=="approve": e.status=Enrollment.APPROVED; e.save(update_fields=["status"]); messages.success(request,f"{e.student.full_name} was approved.")
        elif action=="reject": e.status=Enrollment.REJECTED; e.save(update_fields=["status"]); messages.info(request,f"{e.student.full_name}'s request was rejected.")
    return redirect("academics:detail",pk=s.pk)

def join_subject(request,code):
    subject=get_object_or_404(Subject,invite_code=code)
    if not request.user.is_authenticated:
        return redirect(f"{reverse('accounts:signup')}?invite={code}")
    if not hasattr(request.user,"profile") or request.user.profile.role!=Profile.STUDENT:
        raise PermissionDenied("Only student accounts can request to join a class.")
    student=getattr(request.user,"student_record",None)
    if student is None:
        messages.error(request,"Your account does not have a student profile. Please contact your school.")
        return redirect("dashboard:home")
    enrollment,created=Enrollment.objects.get_or_create(student=student,subject=subject,defaults={"status":Enrollment.PENDING})
    if not created and enrollment.status==Enrollment.REJECTED:
        enrollment.status=Enrollment.PENDING; enrollment.save(update_fields=["status"])
    if enrollment.status==Enrollment.APPROVED:
        messages.info(request,"You are already enrolled in this class.")
    else:
        messages.success(request,"Your request was sent. Wait for your professor to approve it.")
    return redirect("dashboard:home")

@login_required
@prof
def subject_delete(request,pk):
    s=get_object_or_404(Subject,pk=pk,professor=request.user)
    if request.method=="POST":
        s.delete(); messages.success(request,"Subject deleted."); return redirect("academics:list")
    return render(request,"students/confirm_delete.html",{"object":s})
