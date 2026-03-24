from django.contrib.auth.models import AbstractUser
from django.db import models

class Division(models.Model):
    name = models.CharField(max_length=200, unique=True)
    code = models.CharField(max_length=50, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return self.name

class CustomUser(AbstractUser):
    USER_ROLES = (
        ('admin', 'Administrator'),
        ('division', 'Division User'),
    )
    
    division = models.OneToOneField(Division, on_delete=models.SET_NULL, null=True, blank=True)
    role = models.CharField(max_length=20, choices=USER_ROLES, default='division')
    phone_number = models.CharField(max_length=20, blank=True)
    
    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"
    
    @property
    def is_admin(self):
        return self.role == 'admin'
    
    @property
    def is_division_user(self):
        return self.role == 'division'
