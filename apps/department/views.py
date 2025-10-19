from django.shortcuts import render
from rest_framework.views import APIView
# Create your views here.
from .serializers import LoginSerializers
from rest_framework.response import Response
from rest_framework import status
from django.contrib.auth import authenticate,login,logout
from utils import aeser
from django.conf import settings
from .models import OAUser,UserStatusChoices,OADepartment, CarouselImage
from .serializers import DepartmentTreeSerializer,DepartmentSerializer, CarouselImageSerializer
from rest_framework.generics import ListAPIView
from rest_framework.viewsets import ModelViewSet
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework import exceptions
from rest_framework.parsers import MultiPartParser, FormParser
from django.db.models import Count


class LoginView(APIView):
    permission_classes = [AllowAny]
    
    def post(self,request):
        serializer = LoginSerializers(data=request.data)
        if serializer.is_valid():
            user = serializer.validated_data.get('user')
            #生成token
            aes = aeser.AESCipher(settings.SECRET_KEY)
            token = aes.encrypt(user.uid)
            return Response(data={'token':token},status=status.HTTP_200_OK)
        else:
            detail = list(serializer.errors.values())[0][0]
            return Response(data={'detail':detail},status=status.HTTP_400_BAD_REQUEST)

class DepartmentTreeView(APIView):
    """
    获取部门树形结构
    """
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        # 获取所有顶级部门（没有父级的活跃部门）
        top_departments = OADepartment.objects.filter(parent=None, is_active=True)
        serializer = DepartmentTreeSerializer(top_departments, many=True)
        return Response(serializer.data)


class DepartmentStatsView(APIView):
    """
    获取部门员工统计信息
    """
    permission_classes = [IsAuthenticated]
    
    def get(self, request):
        # 获取各部门及其员工数量
        departments = OADepartment.objects.annotate(
            employee_count=Count('staffs')
        ).filter(is_active=True)
        
        # 构造返回数据
        stats_data = [
            {
                'id': dept.id,
                'name': dept.name,
                'employee_count': dept.employee_count
            }
            for dept in departments
        ]
        
        return Response(stats_data)


class DepartmentViewSet(ModelViewSet):
    """
    部门管理视图集
    """
    queryset = OADepartment.objects.all()
    serializer_class = DepartmentSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        # 支持通过查询参数过滤
        queryset = OADepartment.objects.all()
        is_active = self.request.query_params.get('is_active', None)
        if is_active is not None:
            queryset = queryset.filter(is_active=is_active.lower() == 'true')
        return queryset
    
    def create(self, request, *args, **kwargs):
        # 检查当前用户是否属于董事会部门
        if not (request.user.department and request.user.department.name == '董事会'):
            return Response({'detail': '您没有权限执行此操作'}, status=status.HTTP_403_FORBIDDEN)
        return super().create(request, *args, **kwargs)
    
    def update(self, request, *args, **kwargs):
        # 检查当前用户是否属于董事会部门
        if not (request.user.department and request.user.department.name == '董事会'):
            return Response({'detail': '您没有权限执行此操作'}, status=status.HTTP_403_FORBIDDEN)
        return super().update(request, *args, **kwargs)
    
    def destroy(self, request, *args, **kwargs):
        """
        重写删除方法，防止删除有员工关联的部门
        """
        # 检查当前用户是否属于董事会部门
        if not (request.user.department and request.user.department.name == '董事会'):
            return Response({'detail': '您没有权限执行此操作'}, status=status.HTTP_403_FORBIDDEN)
            
        instance = self.get_object()
        # 检查是否有员工属于这个部门
        if instance.staffs.exists():
            raise exceptions.ValidationError("该部门下还有员工，不能删除")
        return super().destroy(request, *args, **kwargs)
    
    @action(detail=True, methods=['delete'])
    def remove_leader(self, request, pk=None):
        """
        移除部门领导
        """
        # 检查当前用户是否属于董事会部门
        if not (request.user.department and request.user.department.name == '董事会'):
            return Response({'detail': '您没有权限执行此操作'}, status=status.HTTP_403_FORBIDDEN)
            
        department = self.get_object()
        if department.leader:
            department.leader = None
            department.save()
            return Response({'detail': '已移除部门领导'}, status=status.HTTP_200_OK)
        else:
            return Response({'detail': '该部门没有设置领导'}, status=status.HTTP_400_BAD_REQUEST)
    
    @action(detail=True, methods=['get'])
    def hierarchy(self, request, pk=None):
        """
        获取部门的层级路径
        """
        department = self.get_object()
        from .department_utils import get_department_hierarchy
        hierarchy = get_department_hierarchy(department)
        return Response(hierarchy)
    
    @action(detail=True, methods=['get'])
    def descendants(self, request, pk=None):
        """
        获取部门的所有后代部门
        """
        department = self.get_object()
        from .department_utils import get_all_descendants
        descendants = get_all_descendants(department)
        serializer = self.get_serializer(descendants, many=True)
        return Response(serializer.data)

class CarouselImageViewSet(ModelViewSet):
    """
    轮播图管理视图集
    """
    queryset = CarouselImage.objects.all()
    serializer_class = CarouselImageSerializer
    parser_classes = (MultiPartParser, FormParser)  # 支持文件上传
    
    def get_permissions(self):
        """
        根据不同的操作设置不同的权限
        list操作（获取轮播图列表）不需要认证
        OPTIONS请求也不需要认证（用于CORS预检）
        其他操作需要认证
        """
        if not hasattr(self, 'action') or self.action in ['list', 'metadata']:
            # 获取列表不需要认证（用于登录页和首页展示）
            # metadata用于OPTIONS请求，也不需要认证
            # 当没有action属性时（如OPTIONS请求处理过程中），也不需要认证
            permission_classes = []
        elif self.action in ['create', 'update', 'partial_update', 'destroy']:
            # 这些操作需要认证和特定权限
            permission_classes = [IsAuthenticated]
        else:
            # 其他操作只需要基本认证
            permission_classes = [IsAuthenticated]
        return [permission() for permission in permission_classes]
    
    def get_queryset(self):
        # 只返回启用的轮播图
        queryset = CarouselImage.objects.filter(is_active=True).order_by('order', 'created_at')
        # 如果是列表请求，返回所有数据而不是分页数据
        if self.action == 'list' and not self.request.query_params.get('page'):
            return queryset
        return queryset
    
    def list(self, request, *args, **kwargs):
        # 对于轮播图列表，如果没指定分页参数，则返回所有数据而不是分页格式
        if not request.query_params.get('page'):
            queryset = self.filter_queryset(self.get_queryset())
            serializer = self.get_serializer(queryset, many=True)
            return Response(serializer.data)
        # 如果有分页参数，使用默认的分页行为
        return super().list(request, *args, **kwargs)
    
    def create(self, request, *args, **kwargs):
        # 检查当前用户是否属于董事会部门
        if not (request.user.department and request.user.department.name == '董事会'):
            return Response({'detail': '您没有权限执行此操作'}, status=status.HTTP_403_FORBIDDEN)
        return super().create(request, *args, **kwargs)
    
    def update(self, request, *args, **kwargs):
        # 检查当前用户是否属于董事会部门
        if not (request.user.department and request.user.department.name == '董事会'):
            return Response({'detail': '您没有权限执行此操作'}, status=status.HTTP_403_FORBIDDEN)
        return super().update(request, *args, **kwargs)
    
    def destroy(self, request, *args, **kwargs):
        # 检查当前用户是否属于董事会部门
        if not (request.user.department and request.user.department.name == '董事会'):
            return Response({'detail': '您没有权限执行此操作'}, status=status.HTTP_403_FORBIDDEN)
        return super().destroy(request, *args, **kwargs)


# apps/home/views.py
class HealthCheckView(APIView):
    def get(self, request):
        return Response({"code": 200})


