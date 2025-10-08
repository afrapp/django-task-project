from django.urls import path
from . import views

urlpatterns = [
    path('login/', views.login_view, name='login'),
        
        #Super admin
    path('superadmin/dashboard/', views.superadmin_dashboard, name='superadmin-dashboard'),
    path('superadmin/users/', views.superadmin_users, name='superadmin-users'),
    path('superadmin/tasks/', views.superadmin_tasks, name='superadmin-tasks'),
    path('superadmin/users/create/', views.superadmin_create_user, name='superadmin-create-user'),
    path('superadmin/tasks/<int:task_id>/edit/', views.superadmin_edit_task, name='superadmin-task-edit'),
    path('superadmin/tasks/<int:task_id>/delete/', views.superadmin_delete_task, name='superadmin-task-delete'),

         # Custom admin routes
    path('custom-admin/dashboard/', views.admin_dashboard, name='admin-dashboard'),
    path('custom-admin/users/', views.admin_users, name='admin-users'),
    path('custom-admin/tasks/', views.admin_tasks, name='admin-tasks'),
    path('custom-admin/tasks/create/', views.admin_create_task, name='admin-task-create'),
    path('custom-admin/tasks/<int:task_id>/edit/', views.admin_edit_task, name='admin-task-edit'),
    path('custom-admin/tasks/<int:task_id>/delete/', views.admin_delete_task, name='admin-task-delete'),
    path('custom-admin/tasks/<int:task_id>/report/', views.admin_task_report, name='admin-task-report'),

    path('logout/', views.logout_view, name='logout'),

]
