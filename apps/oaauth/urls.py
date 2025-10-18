from django.urls import path
from . import views

urlpatterns = [
    path('login/', views.LoginView.as_view(), name='login'),
    path('resetpwd/', views.ResetPwdView.as_view(), name='resetpwd'),
]