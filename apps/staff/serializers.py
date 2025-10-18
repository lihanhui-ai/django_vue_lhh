from django.template.context_processors import request
from rest_framework import serializers

from django.contrib.auth import get_user_model
from apps.department.serializers import DepartmentSerializer

OAUser = get_user_model()


class AddStaffSerializer(serializers.Serializer):
    email = serializers.EmailField(error_messages={"required": "请输入邮箱","invalid": "邮箱格式错误"})
    realname = serializers.CharField(max_length=100, required=False,error_messages={"required": "请输入真实姓名"})
    password = serializers.CharField(min_length=6,max_length=20, required=False,error_messages={"required": "请输入密码"})
    department = serializers.IntegerField(required=False)

    def validate(self, attrs):
        """
        验证邮箱是否已存在
        """
        request = self.context['request']
        email = attrs.get('email')
        if OAUser.objects.filter(email=email).exists():
            raise serializers.ValidationError("邮箱已存在")

        # 检查当前用户是否为超级用户或部门领导
        if not request.user.is_superuser:
            if not request.user.department or request.user.department.leader != request.user:
                raise serializers.ValidationError("您没有权限添加员工")
        return attrs


class StaffListSerializer(serializers.ModelSerializer):
    # 使用DepartmentSerializer来包含完整的部门信息
    department = DepartmentSerializer(read_only=True)
    
    class Meta:
        model = OAUser
        fields = ['uid', 'realname', 'email', 'date_joined', 'status', 'department']


class StaffSerializer(serializers.ModelSerializer):
    # 添加部门序列化器以包含完整的部门信息
    department = DepartmentSerializer(read_only=True)
    
    class Meta:
        model = OAUser
        fields = ['uid', 'realname', 'email', 'date_joined', 'status', 'department']
        read_only_fields = ['uid', 'date_joined']


# 添加用于更新员工状态的序列化器
class StaffStatusSerializer(serializers.ModelSerializer):
    class Meta:
        model = OAUser
        fields = ['status']