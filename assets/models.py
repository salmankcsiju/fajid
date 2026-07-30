from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from employees.models import Employee

class AssetCategory(models.Model):
    name = models.CharField(max_length=100, unique=True)
    code = models.CharField(max_length=20, unique=True, help_text="Short code prefix (e.g. LAP, MOB, SIM)")
    description = models.TextField(blank=True, default='')
    icon = models.CharField(max_length=50, default='bi-box-seam', help_text="Bootstrap icon class e.g. bi-laptop")
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['name']
        verbose_name = 'Asset Category'
        verbose_name_plural = 'Asset Categories'

    def __str__(self):
        return f"{self.name} ({self.code})"

class Asset(models.Model):
    STATUS_CHOICES = (
        ('Available', 'Available'),
        ('Assigned', 'Assigned'),
        ('Reserved', 'Reserved'),
        ('Under Maintenance', 'Under Maintenance'),
        ('Damaged', 'Damaged'),
        ('Lost', 'Lost'),
        ('Returned', 'Returned'),
        ('Retired', 'Retired'),
    )

    CONDITION_CHOICES = (
        ('New', 'New'),
        ('Good', 'Good'),
        ('Fair', 'Fair'),
        ('Poor', 'Poor'),
        ('Damaged', 'Damaged'),
    )

    asset_code = models.CharField(max_length=50, unique=True, help_text="Unique asset identifier (e.g. FAJ-LAP-0001)")
    asset_name = models.CharField(max_length=150)
    category = models.ForeignKey(AssetCategory, on_delete=models.PROTECT, related_name='assets')
    
    brand_name = models.CharField(max_length=100, blank=True, default='', help_text="Manufacturer / Brand")
    model_name = models.CharField(max_length=100, blank=True, default='', help_text="Model Name / Number")

    serial_number = models.CharField(max_length=100, blank=True, default='')
    barcode = models.CharField(max_length=100, blank=True, default='')
    qr_code = models.ImageField(upload_to='assets/qr_codes/', blank=True, null=True)

    purchase_date = models.DateField(blank=True, null=True)
    purchase_price = models.DecimalField(max_digits=12, decimal_places=2, null=True, blank=True)
    vendor = models.CharField(max_length=150, blank=True, default='')
    warranty_expiry_date = models.DateField(blank=True, null=True)

    current_status = models.CharField(max_length=30, choices=STATUS_CHOICES, default='Available')
    condition = models.CharField(max_length=30, choices=CONDITION_CHOICES, default='Good')
    location = models.CharField(max_length=150, blank=True, default='Main Office')
    description = models.TextField(blank=True, default='')
    notes = models.TextField(blank=True, default='')
    
    asset_image = models.ImageField(upload_to='assets/images/', blank=True, null=True)

    is_deleted = models.BooleanField(default=False)
    deleted_at = models.DateTimeField(blank=True, null=True)
    deleted_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='deleted_assets')

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='created_assets')
    updated_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='updated_assets')

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Asset'
        verbose_name_plural = 'Assets'

    def active_assignment(self):
        return self.assignments.filter(assignment_status='Active').first()

    def get_assigned_employee(self):
        active = self.active_assignment()
        return active.employee if active else None

    def get_image_url(self):
        if self.asset_image and hasattr(self.asset_image, 'url'):
            return self.asset_image.url
        return None

    def __str__(self):
        return f"{self.asset_name} ({self.asset_code})"

class AssetAssignment(models.Model):
    ASSIGNMENT_STATUS_CHOICES = (
        ('Active', 'Active'),
        ('Returned', 'Returned'),
        ('Transferred', 'Transferred'),
        ('Cancelled', 'Cancelled'),
    )

    asset = models.ForeignKey(Asset, on_delete=models.CASCADE, related_name='assignments')
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name='assignments')
    assigned_date = models.DateTimeField(default=timezone.now)
    expected_return_date = models.DateField(blank=True, null=True)
    returned_date = models.DateTimeField(blank=True, null=True)
    
    assignment_status = models.CharField(max_length=20, choices=ASSIGNMENT_STATUS_CHOICES, default='Active')
    condition_at_assignment = models.CharField(max_length=30, choices=Asset.CONDITION_CHOICES, default='Good')
    condition_at_return = models.CharField(max_length=30, choices=Asset.CONDITION_CHOICES, blank=True, default='')

    assignment_notes = models.TextField(blank=True, default='')
    return_notes = models.TextField(blank=True, default='')

    assigned_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='assigned_items')
    returned_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='returned_items')

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-assigned_date']
        verbose_name = 'Asset Assignment'
        verbose_name_plural = 'Asset Assignments'

    def __str__(self):
        return f"{self.asset.asset_code} -> {self.employee.full_name} ({self.assignment_status})"
