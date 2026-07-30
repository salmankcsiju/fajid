from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone

class Designation(models.Model):
    name = models.CharField(max_length=100, unique=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['name']
        verbose_name = 'Designation'
        verbose_name_plural = 'Designations'

    def __str__(self):
        return self.name

class Site(models.Model):
    name = models.CharField(max_length=100, unique=True)
    location_address = models.CharField(max_length=255, blank=True, default='')
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['name']
        verbose_name = 'Site'
        verbose_name_plural = 'Sites'

    def __str__(self):
        return self.name

class Employee(models.Model):
    employee_id = models.CharField(max_length=50, unique=True, help_text="Employee Number / ID (e.g. EMP-1001)")
    full_name = models.CharField(max_length=150)
    designation = models.ForeignKey(Designation, on_delete=models.SET_NULL, null=True, blank=True, related_name='employees')
    site = models.ForeignKey(Site, on_delete=models.SET_NULL, null=True, blank=True, related_name='employees')
    phone_number = models.CharField(max_length=20, blank=True, default='')
    profile_photo = models.ImageField(upload_to='employees/photos/', blank=True, null=True)

    # Soft delete tracking
    is_deleted = models.BooleanField(default=False)
    deleted_at = models.DateTimeField(blank=True, null=True)
    deleted_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='deleted_employees')

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['full_name']
        verbose_name = 'Employee'
        verbose_name_plural = 'Employees'

    def save(self, *args, **kwargs):
        if not self.employee_id:
            last_emp = Employee.objects.all().order_by('-id').first()
            next_num = (last_emp.id + 1) if last_emp else 1
            self.employee_id = f"EMP-{next_num:03d}"
        super().save(*args, **kwargs)

    def soft_delete(self, user=None):
        self.is_deleted = True
        self.deleted_at = timezone.now()
        self.deleted_by = user
        self.save()

    def get_profile_photo_url(self):
        if self.profile_photo and hasattr(self.profile_photo, 'url'):
            return self.profile_photo.url
        return '/static/images/default-avatar.png'

    def active_assigned_assets_count(self):
        return self.assignments.filter(assignment_status='Active').count()

    def __str__(self):
        return f"{self.full_name} ({self.employee_id})"
