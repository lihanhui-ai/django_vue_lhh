from rest_framework import serializers
from django.core.validators import FileExtensionValidator,get_available_image_extensions

class UploadImageSerializer(serializers.Serializer):
    """
    图片上传序列化器
    """
    image = serializers.ImageField(
        validators=[FileExtensionValidator(allowed_extensions=get_available_image_extensions())],
        error_messages = {
            'invalid_extension': '仅支持上传图片',
            'required': '请上传图片',
            'invalid_image': '上传的图片格式有误'
        }
    )
    
    def validate_image(self, value):
        if value.size > 1024 * 1024 * 5:
            raise serializers.ValidationError('图片大小不能超过5M')
        return value