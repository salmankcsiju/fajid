from django.db import models
from django.contrib.auth.models import User

class ActivityLog(models.Model):
    ACTION_CHOICES = (
        ('LOGIN', 'Login'),
        ('LOGOUT', 'Logout'),
        ('CREATE', 'Create'),
        ('UPDATE', 'Update'),
        ('DELETE', 'Delete'),
        ('ASSIGN', 'Asset Assignment'),
        ('RETURN', 'Asset Return'),
        ('TRANSFER', 'Asset Transfer'),
        ('STATUS_CHANGE', 'Status Change'),
    )

    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='activity_logs')
    action_type = models.CharField(max_length=50, choices=ACTION_CHOICES)
    object_type = models.CharField(max_length=100, blank=True, default='')
    object_id = models.CharField(max_length=100, blank=True, default='')
    object_representation = models.CharField(max_length=255, blank=True, default='')
    description = models.TextField()
    previous_data = models.JSONField(blank=True, null=True, default=dict)
    new_data = models.JSONField(blank=True, null=True, default=dict)
    ip_address = models.GenericIPAddressField(blank=True, null=True)
    user_agent = models.TextField(blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Activity Log'
        verbose_name_plural = 'Activity Logs'

    def __str__(self):
        user_str = self.user.username if self.user else 'System'
        return f"{self.created_at.strftime('%Y-%m-%d %H:%M')} | {user_str} | {self.get_action_type_display()} - {self.description[:50]}"
