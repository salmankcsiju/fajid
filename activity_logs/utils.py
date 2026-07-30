from activity_logs.models import ActivityLog

def get_client_ip(request):
    if not request:
        return None
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0].strip()
    else:
        ip = request.META.get('REMOTE_ADDR')
    return ip

def log_activity(user, action_type, object_type='', object_id='', object_repr='', description='', previous_data=None, new_data=None, request=None):
    """
    Safely creates an ActivityLog entry.
    Prevents password leakage and handles missing attributes gracefully.
    """
    try:
        ip_address = get_client_ip(request) if request else None
        user_agent = request.META.get('HTTP_USER_AGENT', '') if request else ''
        
        # Clean sensitive keys from previous/new data dictionaries
        def sanitize_dict(d):
            if not isinstance(d, dict):
                return d
            sanitized = {}
            for k, v in d.items():
                if any(sensitive in k.lower() for sensitive in ['password', 'secret', 'token', 'csrf']):
                    sanitized[k] = '[REDACTED]'
                else:
                    sanitized[k] = str(v) if not isinstance(v, (dict, list, int, float, bool, type(None))) else v
            return sanitized

        clean_prev = sanitize_dict(previous_data) if previous_data else {}
        clean_new = sanitize_dict(new_data) if new_data else {}

        ActivityLog.objects.create(
            user=user if (user and user.is_authenticated) else None,
            action_type=action_type,
            object_type=object_type,
            object_id=str(object_id) if object_id else '',
            object_representation=str(object_repr) if object_repr else '',
            description=description,
            previous_data=clean_prev,
            new_data=clean_new,
            ip_address=ip_address,
            user_agent=user_agent
        )
    except Exception as e:
        # Logging fail-safe to prevent breaking primary transactions
        print(f"Failed to record activity log: {e}")
