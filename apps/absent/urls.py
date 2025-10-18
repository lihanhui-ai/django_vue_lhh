from django.urls import path, include
from rest_framework.routers import SimpleRouter
from . import views

app_name = 'absent'

router = SimpleRouter()
router.register('absent', views.AbsentViewSet)

urlpatterns = [
    path('', include(router.urls)),
    path('type/', views.absent_type_list, name='type'),
    path('responder/', views.AbsentViewSet.as_view({'get': 'responder'}), name='responder'),
]