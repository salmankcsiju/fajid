from django.urls import path
from employees import views

app_name = 'employees'

urlpatterns = [
    # Employee Directory
    path('employees/', views.EmployeeListView.as_view(), name='list'),
    path('employees/add/', views.EmployeeCreateView.as_view(), name='add'),
    path('employees/<int:pk>/', views.EmployeeDetailView.as_view(), name='detail'),
    path('employees/<int:pk>/edit/', views.EmployeeUpdateView.as_view(), name='edit'),
    path('employees/<int:pk>/delete/', views.EmployeeDeleteView.as_view(), name='delete'),

    # Designation Master Data
    path('designations/', views.DesignationListView.as_view(), name='designations_list'),
    path('designations/add/', views.DesignationCreateView.as_view(), name='designation_add'),
    path('designations/<int:pk>/edit/', views.DesignationUpdateView.as_view(), name='designation_edit'),

    # Workplace Site Master Data
    path('sites/', views.SiteListView.as_view(), name='sites_list'),
    path('sites/add/', views.SiteCreateView.as_view(), name='site_add'),
    path('sites/<int:pk>/edit/', views.SiteUpdateView.as_view(), name='site_edit'),
]
