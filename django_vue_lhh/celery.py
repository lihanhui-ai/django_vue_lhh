import os
from celery import Celery

# 设置 Django 的设置模块
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'django_vue_lhh.settings')

# 创建 Celery 实例
app = Celery('django_vue_lhh')

# 使用 Django 的设置文件来配置 Celery
app.config_from_object('django.conf:settings', namespace='CELERY')

# 自动从所有已注册的 Django 应用中加载任务
app.autodiscover_tasks()

@app.task(bind=True)
def debug_task(self):
    print(f'Request: {self.request!r}')