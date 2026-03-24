from django.urls import path
from . import views

app_name = 'reports'

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('report/create/', views.ReportCreateView.as_view(), name='report_create'),
    path('report/<int:pk>/', views.ReportDetailView.as_view(), name='report_detail'),
    path('report/<int:pk>/edit/', views.ReportUpdateView.as_view(), name='report_update'),
    path('report/<int:pk>/review/', views.mark_report_reviewed, name='mark_reviewed'),
    path('report/<int:pk>/export/', views.export_single_report_excel, name='export_single_report_excel'),
    path('reports/', views.ReportListView.as_view(), name='report_list'),
    path('reviewed-reports/', views.reviewed_reports, name='reviewed_reports'),
    path('reviewed-reports/export/', views.export_reviewed_reports_excel, name='export_reviewed_reports_excel'),
    path('reviewed-reports/export-selected/', views.export_selected_reports_excel, name='export_selected_reports_excel'),
]
