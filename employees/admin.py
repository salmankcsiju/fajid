from django.contrib import admin
from employees.models import Employee, Designation, Site

@admin.register(Designation)
class DesignationAdmin(admin.ModelAdmin):
    list_display = ('name', 'is_active', 'created_at')
    search_fields = ('name',)

@admin.register(Site)
class SiteAdmin(admin.ModelAdmin):
    list_display = ('name', 'location_address', 'is_active', 'created_at')
    search_fields = ('name', 'location_address')

@admin.register(Employee)
class EmployeeAdmin(admin.ModelAdmin):
    list_display = ('employee_id', 'full_name', 'designation', 'site', 'phone_number', 'is_deleted', 'created_at')
    list_filter = ('designation', 'site', 'is_deleted')
    search_fields = ('employee_id', 'full_name', 'phone_number')
    ordering = ('full_name',)
