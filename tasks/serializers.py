from rest_framework import serializers
from django.contrib.auth.models import User
from .models import Profile, Task


# User Serializer
# -------------------------------
class UserCreateSerializer(serializers.ModelSerializer):
    role = serializers.ChoiceField(
        choices=Profile.ROLE_CHOICES, write_only=True
    )  # Role is write-only

    class Meta:
        model = User
        fields = ['id', 'username', 'password', 'first_name', 'last_name', 'email', 'role']
        extra_kwargs = {'password': {'write_only': True}}

    def create(self, validated_data):
        role = validated_data.pop('role')
        password = validated_data.pop('password')
        user = User.objects.create(**validated_data)
        user.set_password(password)
        user.save()
        # Create Profile separately
        Profile.objects.create(user=user, role=role)
        return user



# Task Serializer (read-only for viewing/updating tasks)
# -------------------------------
class TaskSerializer(serializers.ModelSerializer):
    class Meta:
        model = Task
        fields = '__all__'
        read_only_fields = ['assigned_to', 'title', 'description', 'due_date', 'created_at', 'updated_at']



# Task Create/Assign Serializer
# -------------------------------
class TaskCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Task
        fields = ['id', 'title', 'description', 'assigned_to', 'due_date', 'status']

    def validate_assigned_to(self, value):
        user = self.context['request'].user
        # Admins can assign tasks only to their own users
        if user.profile.role == 'admin' and getattr(value.profile, 'assigned_admin', None) != user:
            raise serializers.ValidationError("Admin can assign tasks only to their own users.")
        return value



# Task Completion Report Serializer
# -------------------------------
class TaskCompletionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Task
        fields = ['id', 'title', 'status', 'completion_report', 'worked_hours']
        read_only_fields = ['title', 'status']

    def validate(self, data):
        """
        Ensure that completion report and worked hours are provided
        when marking a task as completed.
        """
        status = (self.instance.status if self.instance else "").lower()
        if status == 'completed':
            completion_report = data.get('completion_report')
            worked_hours = data.get('worked_hours')
            if not completion_report or worked_hours is None:
                raise serializers.ValidationError({
                    "error": "Completion report and worked hours are required when marking as completed."
                })
        return data
