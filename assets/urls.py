from django.urls import path
from assets import views

app_name = 'assets'

urlpatterns = [
    # Asset Management
    path('assets/', views.AssetListView.as_view(), name='list'),
    path('assets/add/', views.AssetCreateView.as_view(), name='add'),
    path('assets/<int:pk>/', views.AssetDetailView.as_view(), name='detail'),
    path('assets/<int:pk>/edit/', views.AssetUpdateView.as_view(), name='edit'),
    path('assets/<int:pk>/delete/', views.AssetDeleteView.as_view(), name='delete'),
    path('assets/<int:pk>/assign/', views.AssetAssignView.as_view(), name='assign'),
    path('assets/<int:pk>/return/', views.AssetReturnView.as_view(), name='return'),
    path('assets/<int:pk>/transfer/', views.AssetTransferView.as_view(), name='transfer'),

    # Categories
    path('asset-categories/', views.CategoryListView.as_view(), name='categories_list'),
    path('asset-categories/add/', views.CategoryCreateView.as_view(), name='category_add'),
    path('asset-categories/<int:pk>/edit/', views.CategoryUpdateView.as_view(), name='category_edit'),
]
