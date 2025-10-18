from django.shortcuts import render
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from apps.department.serializers import LoginSerializers
from apps.department.models import OAUser
from utils import aeser
from django.conf import settings
from rest_framework.permissions import AllowAny, IsAuthenticated
import json
import traceback
import logging

# 获取日志记录器
logger = logging.getLogger(__name__)

class LoginView(APIView):
    permission_classes = [AllowAny]
    
    def post(self, request):
        # 用于调试，打印请求数据
        print("Login request data:", request.data)
        print("Content type:", request.content_type)
        
        try:
            serializer = LoginSerializers(data=request.data)
                
            if serializer.is_valid():
                user = serializer.validated_data.get('user')
                # 生成token
                try:
                    aes = aeser.AESCipher(settings.SECRET_KEY)
                    token = aes.encrypt(user.uid)
                except Exception as e:
                    logger.error(f"Token generation error: {str(e)}")
                    logger.error(traceback.format_exc())
                    return Response(data={'detail': '令牌生成失败'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
                    
                # 构造部门信息
                department_info = None
                try:
                    if user.department:
                        department_info = {
                            'id': user.department.id,
                            'name': user.department.name
                        }
                except Exception as e:
                    logger.error(f"Department info error: {str(e)}")
                    logger.error(traceback.format_exc())
                
                return Response(data={'token': token, 'user': {
                    'uid': user.uid,
                    'email': user.email,
                    'realname': user.realname,
                    'is_superuser': user.is_superuser,  # 添加is_superuser字段
                    'status': user.status,
                    'date_joined': user.date_joined,
                    'department': department_info
                }}, status=status.HTTP_200_OK)
            else:
                detail = list(serializer.errors.values())[0][0]
                return Response(data={'detail': detail}, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            logger.error(f"Login error: {str(e)}")
            logger.error(traceback.format_exc())
            return Response(data={'detail': '服务器内部错误'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


class ResetPwdView(APIView):
    permission_classes = [IsAuthenticated]
    
    def post(self, request):
        try:
            # 获取参数
            old_password = request.data.get('oldpwd')
            new_password1 = request.data.get('pwd1')
            new_password2 = request.data.get('pwd2')
            
            # 检查参数
            if not all([old_password, new_password1, new_password2]):
                return Response(data={'detail': '参数不完整'}, status=status.HTTP_400_BAD_REQUEST)
            
            # 检查新密码是否一致
            if new_password1 != new_password2:
                return Response(data={'detail': '两次输入的新密码不一致'}, status=status.HTTP_400_BAD_REQUEST)
            
            # 检查新密码长度
            if len(new_password1) < 6:
                return Response(data={'detail': '新密码长度不能少于6位'}, status=status.HTTP_400_BAD_REQUEST)
            
            # 验证旧密码
            user = request.user
            if not user.check_password(old_password):
                return Response(data={'detail': '原密码错误'}, status=status.HTTP_400_BAD_REQUEST)
            
            # 更新密码
            user.set_password(new_password1)
            user.save()
            
            return Response(data={'detail': '密码修改成功'}, status=status.HTTP_200_OK)
        except Exception as e:
            logger.error(f"Reset password error: {str(e)}")
            logger.error(traceback.format_exc())
            return Response(data={'detail': '服务器内部错误'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)