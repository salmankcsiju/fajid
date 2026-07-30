from django.urls import path
from activity_logs import views

app_name = 'activity_logs'

urlpatterns = [
    path('', views.ActivityLogListView.as_view(), name='list'),
]
