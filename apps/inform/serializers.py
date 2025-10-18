from rest_framework import serializers
from .models import Inform,InformReads
from apps.department.models import OADepartment
from django.contrib.auth import get_user_model
from apps.oaauth.serializers import UserSerializer

OAUser = get_user_model()

class InformSerializer(serializers.ModelSerializer):
    author = UserSerializer(read_only=True)
    author_name = serializers.CharField(source='author.realname',read_only=True)
    author_department = serializers.CharField(source='author.department.name',read_only=True)
    departments_names = serializers.SerializerMethodField()
    read_count = serializers.SerializerMethodField()
    is_read = serializers.SerializerMethodField()
    # 显式设置departments字段
    departments = serializers.PrimaryKeyRelatedField(
        queryset=OADepartment.objects.all(),
        many=True,
        required=False
    )
    
    class Meta:
        model = Inform
        fields = '__all__'
        read_only_fields = ('author','create_time')
        
    def get_departments_names(self, obj):
        return [dept.name for dept in obj.departments.all()]
    
    def get_read_count(self, obj):
        return obj.reads.count()
    
    def get_is_read(self, obj):
        request = self.context.get('request')
        if request and hasattr(request, 'user'):
            return obj.reads.filter(user=request.user).exists()
        return False

class InformReadsSerializer(serializers.ModelSerializer):
    class Meta:
        model = InformReads
        fields = '__all__'

class ReadInformSerializer(serializers.Serializer):
    inform_id = serializers.IntegerField(error_messages={'required': '请传入inform的id'})