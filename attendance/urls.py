from django.urls import path
from . import views
app_name="attendance"
urlpatterns=[path("mark/",views.mark_attendance,name="mark"),path("history/",views.history,name="history"),path("reports/",views.report,name="report"),path("export/",views.export_csv,name="export"),path("<int:pk>/edit/",views.edit_record,name="edit"),path("<int:pk>/delete/",views.delete_record,name="delete")]
