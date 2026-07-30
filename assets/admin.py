from django.contrib import admin
from assets.models import AssetCategory, Asset, AssetAssignment

@admin.register(AssetCategory)
class AssetCategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'code', 'icon', 'is_active', 'created_at')
    search_fields = ('name', 'code')

class AssetAssignmentInline(admin.TabularInline):
    model = AssetAssignment
    extra = 0
    readonly_fields = ('assigned_date', 'returned_date', 'assignment_status')

@admin.register(Asset)
class AssetAdmin(admin.ModelAdmin):
    list_display = ('asset_code', 'asset_name', 'category', 'brand_name', 'current_status', 'condition', 'is_deleted')
    list_filter = ('current_status', 'condition', 'category', 'is_deleted')
    search_fields = ('asset_code', 'asset_name', 'serial_number', 'barcode')
    inlines = [AssetAssignmentInline]

@admin.register(AssetAssignment)
class AssetAssignmentAdmin(admin.ModelAdmin):
    list_display = ('asset', 'employee', 'assigned_date', 'returned_date', 'assignment_status', 'condition_at_assignment')
    list_filter = ('assignment_status', 'assigned_date')
    search_fields = ('asset__asset_code', 'employee__full_name', 'employee__employee_id')
