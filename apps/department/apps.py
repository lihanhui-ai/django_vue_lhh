from django.apps import AppConfig


class DepartmentConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.department'
    verbose_name = '部门管理'

    def ready(self):
        try:
            import apps.department.signals  # 如果有信号处理的话
        except ImportError:
            pass