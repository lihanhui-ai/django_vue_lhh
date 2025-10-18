from .utils import get_responder
from rest_framework import serializers
from rest_framework import exceptions
from .models import Absent, AbsentType, AbsentStatusChoices
from apps.department.serializers import UserSerializer
from django.utils import timezone

class AbsentTypeSerializers(serializers.ModelSerializer):
    class Meta:
        model = AbsentType
        fields = '__all__'

class AbsentSerializers(serializers.ModelSerializer):
    # 获取关联的用户信息
    requester = UserSerializer(read_only=True)
    responder = UserSerializer(read_only=True)
    absent_type = AbsentTypeSerializers(read_only=True)
    absent_type_id = serializers.PrimaryKeyRelatedField(
        queryset=AbsentType.objects.all(),
        write_only=True,
        source='absent_type'
    )
    
    class Meta:
        model = Absent
        fields = '__all__'
        read_only_fields = ('requester','responder','absent_type')

    def create(self, validated_data):
        request = self.context['request']
        user = request.user
        
        # 使用新的获取审批人逻辑
        from .utils import get_responder
        responder = get_responder(request)
        
        # 设置状态
        if responder is None or responder == user:
            # 如果审批人是自己或没有审批人，则直接通过
            validated_data['status'] = AbsentStatusChoices.PASS
        else:
            # 否则需要审批
            validated_data['status'] = AbsentStatusChoices.AUDITING
            
        # 设置状态时间为当前时间
        validated_data['status_time'] = timezone.now()
        
        # 设置审批人和申请人
        validated_data['requester'] = user
        validated_data['responder'] = responder
        
        # 创建考勤记录
        absent = Absent.objects.create(**validated_data)
        return absent

    def update(self, instance, validated_data):
        if instance.status != AbsentStatusChoices.AUDITING:
            raise exceptions.APIException(detail='该申请已处理，请勿重复处理')
        request = self.context['request']
        user = request.user
        
        # 检查当前用户是否有权限处理这个考勤申请
        if instance.responder != user:
            raise exceptions.APIException(detail='您无权处理此申请')
            
        instance.status = validated_data['status']
        instance.response_content = validated_data['response_content']
        instance.status_time = timezone.now()  # 添加这行来设置状态时间
        instance.save()
        return instance