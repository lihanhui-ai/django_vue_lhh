from django.shortcuts import render
from rest_framework.viewsets import ModelViewSet
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.generics import ListAPIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.decorators import action, api_view, permission_classes, authentication_classes
from .models import Absent, AbsentType
from .serializers import AbsentSerializers, AbsentTypeSerializers
from apps.department.serializers import UserSerializer
from django.db.models import Q
from django.utils import timezone
from rest_framework import exceptions
from django.http import JsonResponse, HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from django.views.decorators.http import require_http_methods
from rest_framework.decorators import api_view

# Create your views here.

@api_view(['GET'])
@authentication_classes([])  # 禁用认证
@permission_classes([AllowAny])  # 允许任何人访问
@csrf_exempt
def absent_type_list(request):
    """
    获取所有请假类型
    """
    absent_types = AbsentType.objects.all().values('id', 'name')
    absent_types_list = list(absent_types)
    return Response(absent_types_list)

class AbsentViewSet(ModelViewSet):
    queryset = Absent.objects.all()
    serializer_class = AbsentSerializers
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        # 只能查看自己的考勤或者下属的考勤
        if self.action == 'handle_absent':
            # 对于处理考勤操作，允许审批人访问待审批的考勤
            # 或者如果是超级用户，可以处理所有考勤
            if user.is_superuser:
                queryset = Absent.objects.all()
            else:
                queryset = Absent.objects.filter(
                    Q(requester=user) | 
                    Q(responder=user)
                )
        else:
            # 对于列表操作
            if user.is_superuser:
                queryset = Absent.objects.all()
            else:
                queryset = Absent.objects.filter(
                    Q(requester=user) | 
                    Q(responder=user)
                )
        return queryset

    def get_responder_for_user(self, user):
        """
        获取用户的审批人
        规则:
        1. 超级用户的审批人是他们自己
        2. 普通用户的审批人是超级用户
        """
        # 如果是超级用户，审批人是自己
        if user.is_superuser:
            return user
            
        # 如果不是超级用户，查找一个超级用户作为审批人
        from apps.department.models import OAUser
        responder = OAUser.objects.filter(is_superuser=True).first()
        return responder

    def perform_create(self, serializer):
        # 不需要在这里设置 requester 和 responder，因为这些在序列化器中处理
        serializer.save()

    def responder(self, request):
        # 获取审批人
        requester = self.request.user
        responder = self.get_responder_for_user(requester)
        
        if not responder:
            raise exceptions.ValidationError("无法确定审批人，请联系系统管理员")
            
        serializer = UserSerializer(responder)
        return Response(serializer.data)

    @action(detail=False, methods=['get'], url_path='my', permission_classes=[IsAuthenticated])
    def my_absents(self, request):
        # 获取我的考勤
        absents = Absent.objects.filter(requester=request.user)
        page = self.paginate_queryset(absents)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        
        serializer = self.get_serializer(absents, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'], url_path='sub', permission_classes=[IsAuthenticated])
    def sub_absents(self, request):
        # 获取下属的考勤
        user = request.user
        # 如果是超级用户，可以看到所有考勤
        if user.is_superuser:
            absents = Absent.objects.all()
        else:
            # 否则只能看到分配给自己的考勤
            absents = Absent.objects.filter(responder=user)
        page = self.paginate_queryset(absents)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        
        serializer = self.get_serializer(absents, many=True)
        return Response(serializer.data)

    @action(detail=True, methods=['post'], url_path='handle', permission_classes=[IsAuthenticated])
    def handle_absent(self, request, pk=None):
        # 处理考勤
        absent = self.get_object()
        status_val = request.data.get('status')
        response_content = request.data.get('response_content')

        if status_val not in [2, 3]:  # 只能通过或拒绝
            return Response({'detail': '状态值不正确'}, status=status.HTTP_400_BAD_REQUEST)

        absent.status = status_val
        absent.response_content = response_content
        absent.status_time = timezone.now()
        absent.save()

        serializer = self.get_serializer(absent)
        return Response(serializer.data)