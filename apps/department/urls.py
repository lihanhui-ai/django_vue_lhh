from django.urls import path, include
from rest_framework.routers import SimpleRouter
from . import views

app_name = 'department'

router = SimpleRouter()
router.register('carousel', views.CarouselImageViewSet)
router.register('', views.DepartmentViewSet)

urlpatterns = [
    path('tree/', views.DepartmentTreeView.as_view(), name='tree'),
    path('stats/', views.DepartmentStatsView.as_view(), name='stats'),
    path('health', views.HealthCheckView.as_view(), name='health_check'),
    path('', include(router.urls)),
]