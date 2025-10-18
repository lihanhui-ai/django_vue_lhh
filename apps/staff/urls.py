from django.urls import path
from . import views

app_name = 'staff'
urlpatterns = [
    path('active/', views.StaffActiveView.as_view(), name='active'),
    path('activate/<str:email>/', views.activate_user, name='activate_user'),
    path('list/', views.StaffListView.as_view(), name='list'),
    path('add/', views.StaffAddView.as_view(), name='add'),
    path('update_status/<str:uid>/', views.StaffStatusUpdateView.as_view(), name='update_status'),
    path('delete/<str:uid>/', views.StaffDeleteView.as_view(), name='delete'),
    path('export/', views.StaffExportView.as_view(), name='export'),
]