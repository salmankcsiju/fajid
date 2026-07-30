from django.contrib import admin
from activity_logs.models import ActivityLog

@admin.register(ActivityLog)
class ActivityLogAdmin(admin.ModelAdmin):
    list_display = ('created_at', 'user', 'action_type', 'object_type', 'object_representation', 'ip_address')
    list_filter = ('action_type', 'object_type', 'created_at')
    search_fields = ('description', 'object_representation', 'user__username', 'ip_address')
    readonly_fields = ('user', 'action_type', 'object_type', 'object_id', 'object_representation', 'description', 'previous_data', 'new_data', 'ip_address', 'user_agent', 'created_at')
    date_hierarchy = 'created_at'
