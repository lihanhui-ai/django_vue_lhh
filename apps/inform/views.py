from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import Inform,InformReads
from .serializers import InformSerializer,ReadInformSerializer
from django.db.models import Q
from rest_framework import status
from rest_framework.views import APIView
from django.db.models import Prefetch
from django.db import transaction
from django.utils import timezone

class InformViewSet(viewsets.ModelViewSet):
    queryset = Inform.objects.all()
    serializer_class = InformSerializer
    
    def get_queryset(self):
        try:
            # 获取当前用户
            user = self.request.user
            
            # 基础查询集，预加载reads
            queryset = self.queryset.select_related('author').prefetch_related(
                Prefetch('reads', queryset=InformReads.objects.filter(user_id=user.uid)),
                "departments"
            )

            
            # 构建查询条件
            # 1. 公开的通知
            public_condition = Q(public=True)
            
            # 2. 用户自己发布的通知
            author_condition = Q(author=user)
            
            # 3. 用户所在部门的通知（如果用户有部门）
            department_condition = None
            if hasattr(user, 'department') and user.department:
                department_condition = Q(departments=user.department)
            
            # 组合查询条件
            if department_condition:
                queryset = queryset.filter(
                    public_condition | author_condition | department_condition
                )
            else:
                queryset = queryset.filter(
                    public_condition | author_condition
                )
                
            return queryset
        except Exception as e:
            # 打印错误信息以便调试
            print(f"Error in get_queryset method: {str(e)}")
            import traceback
            traceback.print_exc()
            # 返回空查询集而不是抛出异常
            return self.queryset.none()
    
    def perform_create(self, serializer):
        # 设置通知的作者为当前用户
        serializer.save(author=self.request.user)
    
    @action(detail=True, methods=['post'])
    def mark_as_read(self, request, pk=None):
        """标记通知为已读"""
        inform = self.get_object()
        user = request.user
        
        # 创建或获取已读记录
        inform_read, created = inform.reads.get_or_create(
            inform=inform,
            user=user
        )
        
        if created:
            return Response({'status': 'marked as read'}, status=201)
        else:
            return Response({'status': 'already read'}, status=200)
    
    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        if instance.author.uid == request.user.uid:
            self.perform_destroy(instance)
            return Response(status = status.HTTP_204_NO_CONTENT)
        else:
            return Response(status=status.HTTP_403_FORBIDDEN)

    def retrieve(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(instance)
        data = serializer.data
        data['read_count'] = InformReads.objects.filter(inform_id=instance.id).count()
        return Response(data=data)

    def list(self, request, *args, **kwargs):
        try:
            queryset = self.filter_queryset(self.get_queryset())
            page = self.paginate_queryset(queryset)
            if page is not None:
                serializer = self.get_serializer(page, many=True)
                # 为每个通知添加阅读状态
                for item in serializer.data:
                    try:
                        item['read'] = len(item.get('reads', [])) > 0
                    except Exception:
                        item['read'] = False
                return self.get_paginated_response(serializer.data)

            serializer = self.get_serializer(queryset, many=True)
            # 为每个通知添加阅读状态
            for item in serializer.data:
                try:
                    item['read'] = len(item.get('reads', [])) > 0
                except Exception:
                    item['read'] = False
            return Response(serializer.data)
        except Exception as e:
            # 打印错误信息以便调试
            print(f"Error in list method: {str(e)}")
            import traceback
            traceback.print_exc()
            return Response({"detail": f"服务器内部错误: {str(e)}"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

class ReadInformView(APIView):
    """获取已读通知"""
    def post(self, request):
        serializer = ReadInformSerializer(data=request.data)
        if serializer.is_valid():
            inform_id = serializer.validated_data.get('inform_id')
            if InformReads.objects.filter(inform_id=inform_id, user_id=request.user.uid).exists():
                return Response()
            else:
                try:
                    InformReads.objects.create(inform_id=inform_id, user_id=request.user.uid)
                except Exception as e:
                    return Response(data={'detail':'创建已读记录失败'}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
                return Response()
        else:
            # 修复错误处理代码，正确访问序列化器错误信息
            errors = list(serializer.errors.values())
            if errors:
                first_error = errors[0]
                if isinstance(first_error, list) and len(first_error) > 0:
                    error_msg = first_error[0]
                else:
                    error_msg = str(first_error)
            else:
                error_msg = "未知错误"
            return Response(data={'detail': error_msg}, status=status.HTTP_400_BAD_REQUEST)