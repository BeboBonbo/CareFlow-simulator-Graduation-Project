from django.contrib import admin
from django.urls import path
from medical_core.views import equipment_list, login_view
urlpatterns = [
    path('admin/', admin.site.urls),
    path('equipment/', equipment_list),
    path('login/', login_view),
]

from django.urls import path
from medical_core.views import AdminDashboardStats, CommandCenterLogs, DepartmentAnalytics, BillingSummary

urlpatterns = [
    path('admin-stats/', AdminDashboardStats.as_view(), name='admin-stats'),
    path('command-center/', CommandCenterLogs.as_view(), name='command-center'),
    path('departments/', DepartmentAnalytics.as_view(), name='dept-stats'),
    path('billing/', BillingSummary.as_view(), name='billing-summary'),
]
from django.urls import path
from . import views

urlpatterns = [
    path('api/analytics/', views.get_analytics, name='get_analytics'),
    path('api/users/', views.UserListView.as_view(), name='user_list'),
    
    path('api/cases/', views.get_cases, name='get_cases'),
    path('api/cases/<int:pk>/', views.case_detail, name='case_detail'),
    
    path('api/ai-assistant/', views.ai_chat, name='ai_chat'),
]
path('api/ai-assistant/', views.ai_chat, name='ai_chat'),
from django.urls import path
from . import views

urlpatterns = [
    path('api/ai-assistant/', views.ai_assistant_api, name='ai_assistant_api'),
]