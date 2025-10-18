from rest_framework.response import Response
from rest_framework.views import APIView
from .serializers import UploadImageSerializer
import uuid
import os
from django.conf import settings
import logging

# 配置日志
logger = logging.getLogger(__name__)

class UploadImageView(APIView):
    def post(self, request):
        try:
            # 打印请求数据用于调试
            logger.info(f"收到上传请求，请求数据 keys: {list(request.data.keys())}")
            logger.info(f"FILES数据 keys: {list(request.FILES.keys())}")
            
            # 检查是否有文件上传
            if 'image' not in request.FILES:
                logger.error("没有找到上传的文件")
                return Response({
                    'error': 1,
                    "message": "没有找到上传的文件"
                }, status=400)
            
            # 验证文件
            serializer = UploadImageSerializer(data=request.data)
            if not serializer.is_valid():
                logger.error(f"文件验证失败: {serializer.errors}")
                error_message = ""
                for field, errors in serializer.errors.items():
                    error_message += f"{field}: {errors[0]}; "
                return Response({
                    'error': 1,
                    "message": error_message
                }, status=400)
            
            file = serializer.validated_data.get('image')
            logger.info(f"文件名: {file.name}, 大小: {file.size}")
            
            # 生成唯一文件名
            file_extension = file.name.split(".")[-1] if "." in file.name else "jpg"
            file_name = f'{uuid.uuid4()}.{file_extension}'
            # 确保使用正确的路径连接方式
            path = os.path.join(settings.MEDIA_ROOT, file_name)
            
            logger.info(f"文件保存路径: {path}")
            
            # 确保media目录存在
            os.makedirs(settings.MEDIA_ROOT, exist_ok=True)
            
            try:
                with open(path, 'wb') as f:
                    for chunk in file.chunks():
                        f.write(chunk)
                logger.info(f"文件上传成功: {path}")
            except Exception as e:
                logger.error(f"文件保存失败: {str(e)}")
                return Response({'error': 1, "message": f"上传保存失败: {str(e)}"}, status=500)
            
            # 构建可访问的URL
            url = request.build_absolute_uri(settings.MEDIA_URL + file_name)
            logger.info(f"文件访问URL: {url}")
            
            return Response({
                'error': 0,
                "data": {
                    "url": url,
                    "alt": file_name,
                    "href": url
                }
            })
        except Exception as e:
            logger.error(f"上传过程中发生未预期的错误: {str(e)}")
            return Response({'error': 1, "message": f"上传过程中发生错误: {str(e)}"}, status=500)