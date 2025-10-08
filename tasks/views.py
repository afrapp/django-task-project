from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from rest_framework import generics, permissions, serializers
from django import forms
from .models import Profile, Task
from .serializers import UserCreateSerializer, TaskSerializer, TaskCreateSerializer
from rest_framework.permissions import IsAuthenticated
from rest_framework import viewsets




# API Views
# ------------------------------

class IsSuperAdmin(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and hasattr(request.user, 'profile') and request.user.profile.role == 'superadmin'

class IsAdminOrSuperAdmin(permissions.BasePermission):
    def has_permission(self, request, view):
        return request.user.is_authenticated and hasattr(request.user, 'profile') and request.user.profile.role in ['admin', 'superadmin']

class CreateUserAPIView(generics.CreateAPIView):
    queryset = User.objects.all()
    serializer_class = UserCreateSerializer
    permission_classes = [IsSuperAdmin]

# Task list view    

class TaskListAPIView(generics.ListAPIView):
    serializer_class = TaskSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Task.objects.filter(assigned_to=self.request.user)  

#Task assign view

class TaskAssignAPIView(generics.CreateAPIView):
    queryset = Task.objects.all()
    serializer_class = TaskCreateSerializer
    permission_classes = [IsAdminOrSuperAdmin]
    def perform_create(self, serializer):
        user = self.request.user
        assigned_user = serializer.validated_data['assigned_to']
        if user.profile.role == 'admin' and assigned_user.profile.assigned_admin != user:
            raise serializers.ValidationError({"error": "Admin can assign tasks only to their users."})
        serializer.save()

# user Task view    

class UserTaskViewSet(viewsets.ModelViewSet):
    serializer_class = TaskSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        # Return only tasks assigned to the logged-in user
        return Task.objects.filter(assigned_to=self.request.user) 
       
# Task update view

class TaskUpdateAPIView(generics.UpdateAPIView):
    serializer_class = TaskSerializer
    permission_classes = [permissions.IsAuthenticated]
    queryset = Task.objects.all()

    def perform_update(self, serializer):
        data = self.request.data
        if data.get("status") == "Completed" and (
            not data.get("completion_report") or not data.get("worked_hours")
        ):
            raise serializers.ValidationError({
                "error": "Completion report and worked hours required."
            })
        serializer.save()


#Task Report view

class TaskReportAPIView(generics.RetrieveAPIView):
    serializer_class = TaskSerializer
    permission_classes = [IsAdminOrSuperAdmin]
    queryset = Task.objects.all()
    def get_object(self):
        task = super().get_object()
        if task.status != "Completed":
            raise serializers.ValidationError({"error": "Report available only for completed tasks."})
        return task




# Login & Logout
# ------------------------------
def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            if hasattr(user, 'profile') and user.profile.role == 'superadmin':
                return redirect('superadmin-dashboard')
            
            elif hasattr(user, 'profile') and user.profile.role == 'admin':
               return redirect('admin-dashboard')
            # Add more role redirects here if needed
            return redirect('/')
        return render(request, 'login.html', {'error': 'Invalid credentials'})
    return render(request, 'login.html')

def logout_view(request):
    logout(request)
    return redirect('login')


# SuperAdmin Views
# ------------------------------
@login_required
def superadmin_dashboard(request):
    if not hasattr(request.user, 'profile') or request.user.profile.role != 'superadmin':
        return render(request, 'permission_denied.html')

    total_users = Profile.objects.filter(role='user').count()
    total_admins = Profile.objects.filter(role='admin').count()
    total_tasks = Task.objects.all().count()

    context = {
        'total_users': total_users,
        'total_admins': total_admins,
        'total_tasks': total_tasks,
    }
    return render(request, 'superadmin_dashboard.html', context)

@login_required
def superadmin_users(request):
    if not hasattr(request.user, 'profile') or request.user.profile.role != 'superadmin':
        return render(request, 'permission_denied.html')
    users = User.objects.all()
    return render(request, 'superadmin_users.html', {'users': users})

@login_required
def superadmin_tasks(request):
    if not hasattr(request.user, 'profile') or request.user.profile.role != 'superadmin':
        return render(request, 'permission_denied.html')
    tasks = Task.objects.all()  # Fetch all tasks
    return render(request, 'superadmin_tasks.html', {'tasks': tasks})



# tasks/views.py

class SuperAdminUserForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput)
    role = forms.ChoiceField(choices=Profile.ROLE_CHOICES)
    assigned_admin = forms.ModelChoiceField(
        queryset=User.objects.filter(profile__role='admin'),
        required=False,
        label="Assign to Admin"
    )

    class Meta:
        model = User
        fields = ['username', 'first_name', 'last_name', 'email', 'password', 'role', 'assigned_admin']



def superadmin_create_user(request):
    if request.user.profile.role != 'superadmin':
        return render(request, 'permission_denied.html')

    if request.method == 'POST':
        form = SuperAdminUserForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.set_password(form.cleaned_data['password'])
            user.save()
            
            Profile.objects.create(
                user=user,
                role=form.cleaned_data['role'],
                assigned_admin=form.cleaned_data.get('assigned_admin')
            )
            return redirect('superadmin-users')
    else:
        form = SuperAdminUserForm()

    return render(request, 'superadmin_createuser.html', {'form': form})



@login_required
def superadmin_task_report(request, task_id):
    if not hasattr(request.user, 'profile') or request.user.profile.role != 'superadmin':
        return render(request, 'permission_denied.html')
    task = Task.objects.get(id=task_id)
    if task.status != "Completed":
        return render(request, 'error.html', {'message': 'Report available only for completed tasks.'})
    return render(request, 'superadmin_task_report.html', {'task': task})



class TaskForm(forms.ModelForm):
    class Meta:
        model = Task
        fields = ['title', 'description', 'status', 'assigned_to']



def superadmin_edit_task(request, task_id):
    task = get_object_or_404(Task, id=task_id)
    if request.method == "POST":
        form = TaskForm(request.POST, instance=task)
        if form.is_valid():
            form.save()
            messages.success(request, "Task updated successfully!")
            return redirect('superadmin-tasks')
    else:
        form = TaskForm(instance=task)
    return render(request, "superadmin_task_edit.html", {"form": form, "task": task})


# Delete Task
def superadmin_delete_task(request, task_id):
    task = get_object_or_404(Task, id=task_id)
    task.delete()
    messages.success(request, "Task deleted successfully!")
    return redirect('superadmin-tasks')


# SuperAdmin Views
# ------------------------------

@login_required
def admin_dashboard(request):
    if not hasattr(request.user, 'profile') or request.user.profile.role != 'admin':
        return render(request, 'permission_denied.html')

    total_tasks = Task.objects.filter(assigned_to__profile__assigned_admin=request.user).count()
    total_users = Profile.objects.filter(assigned_admin=request.user).count()

    context = {
        'total_tasks': total_tasks,
        'total_users': total_users,
    }
    return render(request, 'admin_dashboard.html', context)

@login_required
def admin_users(request):
    if request.user.profile.role != 'admin':
        return render(request, 'permission_denied.html')

    users = Profile.objects.filter(assigned_admin=request.user)
    return render(request, 'admin_users.html', {'users': users})

@login_required
def admin_tasks(request):
    if request.user.profile.role != 'admin':
        return render(request, 'permission_denied.html')

    tasks = Task.objects.filter(assigned_to__profile__assigned_admin=request.user)
    return render(request, 'admin_tasks.html', {'tasks': tasks})

@login_required
def admin_create_task(request):
    if request.user.profile.role != 'admin':
        return render(request, 'permission_denied.html')

    if request.method == 'POST':
        form = TaskForm(request.POST)
        if form.is_valid():
            task = form.save(commit=False)
            task.save()
            return redirect('admin-tasks')
    else:
        # Limit the users dropdown to only users assigned to this admin
        form = TaskForm()
        form.fields['assigned_to'].queryset = User.objects.filter(profile__assigned_admin=request.user)

    return render(request, 'templates/admin_task_create.html', {'form': form})

@login_required
def admin_edit_task(request, task_id):
    task = get_object_or_404(Task, id=task_id)
    if request.user.profile.role != 'admin' or task.assigned_to.profile.assigned_admin != request.user:
        return render(request, 'permission_denied.html')

    if request.method == 'POST':
        form = TaskForm(request.POST, instance=task)
        if form.is_valid():
            form.save()
            return redirect('admin-tasks')
    else:
        form = TaskForm(instance=task)
        form.fields['assigned_to'].queryset = User.objects.filter(profile__assigned_admin=request.user)

    return render(request, 'admin_task_edit.html', {'form': form, 'task': task})

@login_required
def admin_delete_task(request, task_id):
    task = get_object_or_404(Task, id=task_id)
    if request.user.profile.role != 'admin' or task.assigned_to.profile.assigned_admin != request.user:
        return render(request, 'permission_denied.html')
    task.delete()
    return redirect('admin-tasks')

@login_required
def admin_task_report(request, task_id):
    task = get_object_or_404(Task, id=task_id)
    if request.user.profile.role != 'admin' or task.assigned_to.profile.assigned_admin != request.user:
        return render(request, 'permission_denied.html')
    if task.status != "Completed":
        return render(request, 'error.html', {'message': 'Report available only for completed tasks.'})
    return render(request, 'admin_task_report.html', {'task': task})



































