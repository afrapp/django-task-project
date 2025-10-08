from django.urls import path
from . import views
from rest_framework.routers import DefaultRouter
from .views import UserTaskViewSet,TaskListAPIView,TaskAssignAPIView,CreateUserAPIView,TaskUpdateAPIView,TaskReportAPIView
from django.urls import path, include


router = DefaultRouter()
router.register(r'user-tasks', UserTaskViewSet, basename='user-tasks')

urlpatterns = [
    path('', include(router.urls)),
    path('tasks/', TaskListAPIView.as_view(), name='task-list'),
    path('tasks/assign/', TaskAssignAPIView.as_view(), name='task-assign'),
    path('users/create/', CreateUserAPIView.as_view(), name='user-create'),
    path('tasks/<int:pk>/', TaskUpdateAPIView.as_view(), name='task-update'),
    path('tasks/<int:pk>/report/', TaskReportAPIView.as_view(), name='task-report'),

    
    path('login/', views.login_view, name='login'),
    path('superadmin/dashboard/', views.superadmin_dashboard, name='superadmin-dashboard'),
    path('superadmin/users/', views.superadmin_users, name='superadmin-users'),
    path('superadmin/tasks/', views.superadmin_tasks, name='superadmin-tasks'),
    path('superadmin/users/create/', views.superadmin_create_user, name='superadmin-create-user'),
    path('superadmin/tasks/<int:task_id>/report/', views.superadmin_task_report, name='superadmin-task-report'),

    path('logout/', views.logout_view, name='logout'),
]
