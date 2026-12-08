from datetime import date,timedelta
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from accounts.models import Profile
from students.models import Student
from academics.models import Subject,Enrollment
from attendance.models import Attendance
User=get_user_model()
class Command(BaseCommand):
    help="Create demo professor, subjects, students, enrollments and 14 days of attendance."
    def handle(self,*args,**kwargs):
        professor,_=User.objects.get_or_create(username="professor",defaults={"email":"professor@example.edu","first_name":"Demo","last_name":"Professor"})
        professor.set_password("professor123");professor.save()
        Profile.objects.update_or_create(user=professor,defaults={"role":"Professor"})
        subjects=[]
        for code,name in [("IT-CAP1","IT Capstone 1"),("IT-WEB2","Web Systems 2"),("IT-DB1","Database Systems")]:
            s,_=Subject.objects.get_or_create(subject_code=code,defaults={"subject_name":name,"program":"BSIT","year_level":"3","section":"A","schedule":"Mon/Wed 10:00-11:30 AM","room":"Lab 2","department":"Information Technology","semester":"1st","professor":professor})
            subjects.append(s)
        names=["Ava Santos","Liam Reyes","Mia Cruz","Noah Garcia","Ella Flores","Ethan Ramos","Zoe Mendoza","Lucas Dela Cruz"]
        students=[]
        for i,name in enumerate(names,1):
            sid=f"2026-3A-{i:03d}"
            user,_=User.objects.get_or_create(username=sid,defaults={"email":f"student{i}@example.edu","first_name":name.split()[0],"last_name":name.split()[-1]})
            user.set_password("ChangeMe123!");user.save()
            Profile.objects.update_or_create(user=user,defaults={"role":"Student"})
            st,_=Student.objects.get_or_create(student_id=sid,defaults={"user":user,"full_name":name,"email":user.email,"program":"BSIT","year_level":"3","section":"A","status":"Active"})
            if not st.user_id:st.user=user;st.save()
            students.append(st)
            for subject in subjects:Enrollment.objects.get_or_create(student=st,subject=subject)
        for offset in range(14):
            day=date.today()-timedelta(days=13-offset)
            for si,st in enumerate(students):
                for sj,sub in enumerate(subjects):
                    status=["Present","Present","Absent","Late","Present","Present","Excused"][(offset+si+sj)%7]
                    Attendance.objects.update_or_create(student=st,subject=sub,date=day,defaults={"status":status,"remarks":"","marked_by":professor})
        self.stdout.write(self.style.SUCCESS("Demo data ready. Professor: professor / professor123. Student: 2026-3A-001 / ChangeMe123!"))
