import os
import sys
import django
from django.conf import settings

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# 设置 Django 环境
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'django_vue_lhh.settings')

# 配置 Django
django.setup()

from apps.department.models import OAUser
from apps.absent.models import AbsentType, Absent
from django.test import RequestFactory
from apps.absent.utils import get_responder
from apps.absent.serializers import AbsentSerializers

def test_absent_creation():
    # 获取用户
    user = OAUser.objects.get(email='3066311424@qq.com')
    print(f'User: {user.realname}')
    
    # 创建模拟请求
    request = RequestFactory().post('/')
    request.user = user
    
    # 获取审批人
    responder = get_responder(request)
    print(f'Responder: {responder.realname if responder else None}')
    
    # 准备数据
    absent_type = AbsentType.objects.first()
    data = {
        'title': '测试请假',
        'request_content': '测试内容',
        'absent_type_id': absent_type.id,
        'start_time': '2025-10-08T09:00:00',
        'end_time': '2025-10-08T17:00:00'
    }
    
    # 测试序列化器
    serializer = AbsentSerializers(data=data, context={'request': request})
    is_valid = serializer.is_valid()
    print(f'Serializer valid: {is_valid}')
    
    if not is_valid:
        print(f'Errors: {serializer.errors}')
    else:
        print("Serializer is valid, trying to save...")
        try:
            absent = serializer.save()
            print(f"Absent created successfully: {absent.title}")
        except Exception as e:
            print(f"Error saving absent: {e}")
            import traceback
            traceback.print_exc()

if __name__ == "__main__":
    test_absent_creation()