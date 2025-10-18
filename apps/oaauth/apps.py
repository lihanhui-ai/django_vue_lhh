from django.apps import AppConfig


class OaauthConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.oaauth'
    
    def ready(self):
        # 确保信号处理器被导入
        try:
            import apps.oaauth.signals  # 如果有信号处理的话
        except ImportError:
            pass