from django.shortcuts import render, get_object_or_404
from django.http import HttpResponseRedirect
from django.urls import reverse
from rest_framework.views import APIView
from .models import Staff
from rest_framework.response import Response
from rest_framework import status
from rest_framework.generics import ListAPIView,CreateAPIView, UpdateAPIView, DestroyAPIView
from .serializers import StaffSerializer, AddStaffSerializer, StaffListSerializer, StaffStatusSerializer
from rest_framework import exceptions
from django.core.mail import send_mail
from django.conf import settings
from django.http import JsonResponse, HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from django.views import View
from django.contrib.auth import get_user_model
from django.views.decorators.http import require_http_methods
from django.utils.decorators import method_decorator
from django.db import models
import logging
import json
import pandas as pd
from io import BytesIO

logger = logging.getLogger(__name__)
OAUser = get_user_model()

def activate_user(request, email):
    """通过邮箱直接激活用户，避免CSRF问题"""
    user = get_object_or_404(OAUser, email=email)
    
    if user.status == 1:
        message = "账号已经激活，无需重复激活"
        message_type = "success"
    else:
        user.status = 1
        user.save()
        message = "账号激活成功"
        message_type = "success"
    
    context = {
        'message': message,
        'message_type': message_type,
        'user': user
    }
    
    return render(request, 'activation.html', context)

# Create your views here.
@method_decorator(csrf_exempt, name='dispatch')
class StaffActiveView(View):
    def get(self,request):
        #激活页面
        email = request.GET.get('email')
        user = None
        message = None
        message_type = None
        
        if email:
            try:
                user = OAUser.objects.get(email=email)
                # 检查用户是否已经激活
                if user.status == 1:
                    message = "账号已经激活，无需重复激活"
                    message_type = "success"
            except OAUser.DoesNotExist:
                message = "未找到该邮箱对应的账号，请检查邮箱是否正确"
                message_type = "error"
        
        context = {
            'message': message,
            'message_type': message_type
        }
        if user:
            context['user'] = user
            
        return render(request, 'activation.html', context)

    def post(self,request):
        try:
            # 获取POST数据
            email = request.POST.get('email')
            if not email:
                # 尝试从JSON数据获取
                try:
                    data = json.loads(request.body)
                    email = data.get('email')
                except:
                    pass
                    
            if not email:
                return render(request, 'activation.html', {
                    'message': '邮箱不能为空',
                    'message_type': 'error'
                })
            
            try:
                staff = OAUser.objects.get(email=email)
            except OAUser.DoesNotExist:
                return render(request, 'activation.html', {
                    'message': '该邮箱不存在',
                    'message_type': 'error'
                })
            
            if staff.status == 1:
                return render(request, 'activation.html', {
                    'message': '该邮箱已经激活',
                    'message_type': 'success',
                    'user': staff
                })
            
            # 激活账号
            staff.status = 1  # 1表示已激活状态
            staff.save()
            
            return render(request, 'activation.html', {
                'message': '账号激活成功',
                'message_type': 'success',
                'user': staff
            })
        except Exception as e:
            logger.error(f"账号激活过程中发生错误: {str(e)}")
            return render(request, 'activation.html', {
                'message': f'账号激活过程中发生错误: {str(e)}',
                'message_type': 'error'
            })

class StaffListView(ListAPIView):
    serializer_class = StaffListSerializer  # 使用StaffListSerializer来包含部门信息
    
    def get_queryset(self):
        # 只有超级用户才能查询员工列表
        if not self.request.user.is_superuser:
            # 非超级用户只能看到自己
            return OAUser.objects.filter(uid=self.request.user.uid)
        
        queryset = OAUser.objects.all()
        # 添加搜索功能
        search = self.request.query_params.get('search', None)
        if search:
            queryset = queryset.filter(
                models.Q(realname__icontains=search) |
                models.Q(email__icontains=search)
            )
        return queryset

# 添加员工列表导出为Excel的视图
class StaffExportView(APIView):
    def get(self, request):
        # 检查当前用户是否属于董事会部门
        if not (request.user.department and request.user.department.name == '董事会'):
            return Response({'detail': '您没有权限执行此操作'}, status=status.HTTP_403_FORBIDDEN)
        
        # 获取所有员工数据
        staffs = OAUser.objects.all()
        
        # 准备导出数据
        data = []
        for staff in staffs:
            department_name = staff.department.name if staff.department else '暂无部门'
            status_map = {1: '已激活', 2: '未激活', 3: '已锁定'}
            status_text = status_map.get(staff.status, '未知状态')
            
            data.append({
                '员工ID': staff.uid,
                '姓名': staff.realname,
                '邮箱': staff.email,
                '部门': department_name,
                '状态': status_text,
                '入职时间': staff.date_joined.strftime('%Y-%m-%d %H:%M:%S') if staff.date_joined else ''
            })
        
        # 创建DataFrame
        df = pd.DataFrame(data)
        
        # 将DataFrame写入内存中的Excel文件
        output = BytesIO()
        with pd.ExcelWriter(output, engine='openpyxl') as writer:
            df.to_excel(writer, index=False, sheet_name='员工列表')
        
        # 准备HTTP响应
        output.seek(0)
        response = HttpResponse(
            output.read(),
            content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )
        response['Content-Disposition'] = 'attachment; filename=staff_list.xlsx'
        
        return response

# 添加更新员工状态的视图
class StaffStatusUpdateView(UpdateAPIView):
    queryset = OAUser.objects.all()
    serializer_class = StaffStatusSerializer
    lookup_field = 'uid'
    
    def update(self, request, *args, **kwargs):
        # 检查当前用户是否属于董事会部门
        if not (request.user.department and request.user.department.name == '董事会'):
            return Response({'detail': '您没有权限执行此操作'}, status=status.HTTP_403_FORBIDDEN)
        
        return super().update(request, *args, **kwargs)

# 添加删除员工的视图
class StaffDeleteView(DestroyAPIView):
    queryset = OAUser.objects.all()
    lookup_field = 'uid'
    
    def destroy(self, request, *args, **kwargs):
        # 检查当前用户是否属于董事会部门
        if not (request.user.department and request.user.department.name == '董事会'):
            return Response({'detail': '您没有权限执行此操作'}, status=status.HTTP_403_FORBIDDEN)
        
        # 检查是否试图删除自己
        instance = self.get_object()
        if instance == request.user:
            return Response({'detail': '不能删除自己的账户'}, status=status.HTTP_400_BAD_REQUEST)
            
        return super().destroy(request, *args, **kwargs)

class StaffAddView(CreateAPIView):
    queryset = OAUser.objects.all()
    serializer_class = AddStaffSerializer
    
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        headers = self.get_success_headers(serializer.data)
        return Response({'detail': '员工添加成功'}, status=status.HTTP_201_CREATED, headers=headers)
    
    def perform_create(self, serializer):
        # 获取默认部门
        from apps.department.models import OADepartment
        department_id = serializer.validated_data.get('department')
        if department_id:
            department = OADepartment.objects.get(id=department_id)
        else:
            # 对于超级用户，默认分配到董事会部门
            if getattr(self.request.user, 'is_superuser', False):
                board_dept = OADepartment.objects.filter(name='董事会').first()
                if board_dept:
                    department = board_dept
                else:
                    department = OADepartment.objects.first()
            else:
                department = OADepartment.objects.first()  # 获取第一个部门作为默认部门
                
        if not department:
            raise exceptions.ValidationError("系统中没有可用的部门")
        
        # 获取超级用户作为默认领导
        superuser = OAUser.objects.filter(is_superuser=True).first()
        if not superuser:
            raise exceptions.ValidationError("系统中没有超级用户")
        
        # 从序列化器获取验证后的数据
        email = serializer.validated_data.get('email')
        realname = serializer.validated_data.get('realname')
        password = serializer.validated_data.get('password')
        
        # 创建员工
        staff = OAUser.objects.create_user(
            email=email,
            realname=realname,
            password=password,
            department=department
        )
        staff.status = 2  # 2表示未激活状态
        staff.save()
        
        # 发送激活邮件
        from django.urls import reverse
        activation_url = self.request.build_absolute_uri(
            reverse('staff:activate_user', kwargs={'email': staff.email})
        )
        subject = '【OA系统】账号激活'
        message = f'您已成功注册OA系统，请点击以下链接激活账号：\n{activation_url}'
        from_email = settings.DEFAULT_FROM_EMAIL
        recipient_list = [staff.email]
        
        try:
            send_mail(subject, message, from_email, recipient_list)
        except Exception as e:
            logger.error(f"邮件发送失败: {str(e)}")