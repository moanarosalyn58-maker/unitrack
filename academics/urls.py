from django.urls import path
from . import views
app_name="academics"
urlpatterns=[
    path("",views.subject_list,name="list"),
    path("add/",views.subject_create,name="create"),
    path("join/<uuid:code>/",views.join_subject,name="join"),
    path("<int:pk>/",views.subject_detail,name="detail"),
    path("<int:pk>/requests/<int:enrollment_id>/",views.enrollment_decision,name="decision"),
    path("<int:pk>/edit/",views.subject_edit,name="edit"),
    path("<int:pk>/delete/",views.subject_delete,name="delete"),
]
