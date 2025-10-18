from django.utils.deprecation import MiddlewareMixin
from django.http.response import JsonResponse
from rest_framework.status import HTTP_403_FORBIDDEN
from django.contrib.auth.models import AnonymousUser
from apps.department.models import OAUser
from utils import aeser
from django.conf import settings
import logging

logger = logging.getLogger(__name__)

class LoginCheckMiddleware(MiddlewareMixin):
    keyword = 'JWT'
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        self.white_list = [
            '/api/oaauth/login/',
            '/oaauth/login/',
            '/auth/register/',
            '/auth/logout/',
            '/api/staff/active/',  # 添加激活接口到白名单
            '/api/staff/activate/',  # 添加激活接口到白名单
            '/staff/activate/',  # 添加激活接口到白名单
            '/absent/type/',   # 添加请假类型接口到白名单
            '/api/department/carousel/',  # 添加轮播图接口到白名单（用于OPTIONS预检）
            '/api/oaauth/login'  # 添加不带斜杠的登录路径到白名单
        ]
    def process_view(self,request,view_func,view_args,view_kwargs):
        logger.info(f"Processing request for path: {request.path}")
        logger.info(f"White list: {self.white_list}")
        logger.info(f"Request method: {request.method}")
        
        # 检查请求路径是否在白名单中（支持前缀匹配）
        is_whitelisted = any(request.path.startswith(whitelisted_path) for whitelisted_path in self.white_list)
        
        logger.info(f"Is path in white list: {is_whitelisted}")
        
        # OPTIONS请求（CORS预检）和白名单路径不需要认证
        if is_whitelisted or request.method == 'OPTIONS' or request.path.startswith(settings.MEDIA_URL):
            request.user = AnonymousUser()
            request.auth = None
            return None
        try:
            # 获取 Authorization 头
            auth_header = request.META.get('HTTP_AUTHORIZATION')
            if not auth_header:
                logger.info("No authorization header found")
                return JsonResponse(data={'detail': '请先登录！'}, status=HTTP_403_FORBIDDEN)
            
            # 检查是否以 JWT 开头
            if not auth_header.startswith(self.keyword + ' '):
                logger.info("Authorization header format is incorrect")
                return JsonResponse(data={'detail': '认证格式错误！'}, status=HTTP_403_FORBIDDEN)
            
            # 提取 token
            token = auth_header.split(' ')[1]
            
            # 使用 AES 解密 token 获取用户 ID
            try:
                aes = aeser.AESCipher(settings.SECRET_KEY)
                userid = aes.decrypt(token)
                
                # 获取用户
                try:
                    user = OAUser.objects.get(pk=userid)
                    request.user = user
                    request.auth = token
                except OAUser.DoesNotExist:
                    logger.info("User does not exist")
                    return JsonResponse(data={'detail': '用户不存在！'}, status=HTTP_403_FORBIDDEN)
            except Exception as e:
                logger.error(f"Token decryption error: {str(e)}")
                # 检查是否是填充错误，这通常表示token无效
                if "padding" in str(e).lower():
                    return JsonResponse(data={'detail': 'token无效'}, status=HTTP_403_FORBIDDEN)
                else:
                    # 其他解密错误
                    return JsonResponse(data={'detail': 'token解析失败'}, status=HTTP_403_FORBIDDEN)
                
        except Exception as e:
            logger.error(f"General error in middleware: {str(e)}")
            return JsonResponse(data={'detail': '请先登录！'}, status=HTTP_403_FORBIDDEN)