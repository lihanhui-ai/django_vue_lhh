import jwt
import time
from rest_framework.authentication import BaseAuthentication
from rest_framework import exceptions
from utils import aeser
from django.conf import settings
from apps.department.models import OAUser
import re


def generate_jwt(user):
    expire_time = time.time() + 60*60*24*7
    return jwt.encode({"userid": user.pk, "exp": expire_time}, key=settings.SECRET_KEY)


class UserTokenAuthentication(BaseAuthentication):
    def authenticate(self, request):
        return request._request.user, request._request.auth


class JWTAuthentication(BaseAuthentication):
    def authenticate(self, request):
        #获取token
        token = request.META.get('HTTP_AUTHORIZATION')
        #判断token是否存在
        if not token:
            return None
        #判断token是否符合规范
        if not token.startswith("JWT "):
            return None
        #解析token
        token = token.split(" ")[1]
        try:
            aes = aeser.AESCipher(settings.SECRET_KEY)
            userid = aes.decrypt(token)
            #验证用户是否存在
            user = OAUser.objects.get(pk=userid)
            return (user,None)
        except OAUser.DoesNotExist:
            raise exceptions.AuthenticationFailed("用户不存在")
        except Exception as e:
            # 检查是否是填充错误，这通常表示token无效
            if "padding" in str(e).lower():
                raise exceptions.AuthenticationFailed("token无效")
            else:
                # 其他解密错误
                raise exceptions.AuthenticationFailed("token解析失败")
    
    def authenticate_header(self, request):
        return 'JWT'