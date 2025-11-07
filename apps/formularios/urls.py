from django.urls import path
from . import views

urlpatterns = [
    path('', views.FormListView.as_view(), name='form-list'),
    path('create/', views.FormCreateView.as_view(), name='form-create'),
    path('<int:pk>/', views.FormDetailView.as_view(), name='form-detail'),
    path('<int:pk>/update/', views.FormUpdateView.as_view(), name='form-update'),
    path('<int:pk>/delete/', views.FormDeleteView.as_view(), name='form-delete'),
    path('<int:pk>/builder/', views.FormBuilderView.as_view(), name='form-builder'),
    path('<int:pk>/fill/', views.FormFillView.as_view(), name='form-fill'),
    path('<int:pk>/submissions/', views.FormSubmissionsListView.as_view(), name='form-submissions'),
]
