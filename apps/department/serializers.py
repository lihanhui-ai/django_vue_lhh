from rest_framework import serializers
from .models import OAUser,UserStatusChoices,OADepartment, CarouselImage


class LoginSerializers(serializers.Serializer):
    email = serializers.EmailField(required=True)
    password = serializers.CharField(max_length=20,min_length=6)


    def validate(self,attrs):
        email = attrs.get('email')
        password = attrs.get('password')
        if email and password:
            user = OAUser.objects.filter(email=email).first()
            if not user:
                raise serializers.ValidationError('请输入正确的邮箱')
            if not user.check_password(password):
                raise serializers.ValidationError('请输入正确的密码')
            #判断状态
            if user.status == UserStatusChoices.LOCKEO:
                raise serializers.ValidationError('用户被锁')
            if user.status == UserStatusChoices.UNACTIVE:
                raise serializers.ValidationError('用户未激活')
            attrs['user'] = user
        else:
            raise serializers.ValidationError('请输入正确的邮箱和密码')
        return attrs


class DepartmentTreeSerializer(serializers.ModelSerializer):
    """
    部门树形结构序列化器
    """
    children = serializers.SerializerMethodField()
    
    class Meta:
        model = OADepartment
        fields = ['id', 'name', 'code', 'intro', 'children']
    
    def get_children(self, obj):
        # 递归序列化子部门
        children = obj.children.filter(is_active=True)
        return DepartmentTreeSerializer(children, many=True).data


class DepartmentSerializer(serializers.ModelSerializer):
    """
    部门序列化器
    """
    parent_name = serializers.CharField(source='parent.name', read_only=True)
    
    class Meta:
        model = OADepartment
        fields = '__all__'
        read_only_fields = ('created_at', 'updated_at')


class UserSerializer(serializers.ModelSerializer):
    department = DepartmentSerializer(read_only=True)
    
    class Meta:
        model = OAUser
        fields = ['uid', 'email', 'realname', 'date_joined', 'status', 'department']


class CarouselImageSerializer(serializers.ModelSerializer):
    """轮播图序列化器"""
    image_url = serializers.SerializerMethodField()
    
    class Meta:
        model = CarouselImage
        fields = ['id', 'title', 'image', 'image_url', 'order', 'is_active', 'created_at']
        read_only_fields = ('created_at', 'updated_at')
        # 确保image字段可以被写入
        extra_kwargs = {
            'image': {'write_only': True}
        }
    
    def get_image_url(self, obj):
        request = self.context.get('request')
        if obj.image and request:
            return request.build_absolute_uri(obj.image.url)
        return None