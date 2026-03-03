from rest_framework import viewsets, permissions, status
from rest_framework.response import Response
from rest_framework.decorators import action
from rest_framework_simplejwt.tokens import RefreshToken
from .models import User, Address
from .serializers import (
    UserRegisterSerializer, UserLoginSerializer,
    UserSerializer, AddressSerializer
)

class UserViewSet(viewsets.GenericViewSet):
    """用户视图集（稳定版）"""
    queryset = User.objects.all()  # 必须有这行，否则序列化器会报错
    serializer_class = UserSerializer

    def get_permissions(self):
        """动态权限控制（核心优化：逻辑更清晰）"""
        permission_map = {
            'register': [permissions.AllowAny()],
            'login': [permissions.AllowAny()],
            'profile': [permissions.IsAuthenticated()],
            'update_profile': [permissions.IsAuthenticated()],
        }
        return permission_map.get(self.action, [permissions.IsAuthenticated()])

    @action(methods=['post'], detail=False)
    def register(self, request):
        """用户注册接口（优化返回格式）"""
        serializer = UserRegisterSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()  # 保存并返回用户实例
            # 注册成功后直接返回Token，提升体验
            refresh = RefreshToken.for_user(user)
            return Response({
                "message": "注册成功",
                "data": {
                    "user": UserSerializer(user).data,
                    "refresh": str(refresh),
                    "access": str(refresh.access_token)
                }
            }, status=status.HTTP_201_CREATED)
        return Response({
            "message": "注册失败",
            "errors": serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)

    @action(methods=['post'], detail=False)
    def login(self, request):
        """用户登录接口（核心修复：返回完整用户信息）"""
        serializer = UserLoginSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.validated_data['user']
            refresh = RefreshToken.for_user(user)
            # 返回完整的用户信息 + Token，前端无需二次请求profile
            return Response({
                'refresh': str(refresh),
                'access': str(refresh.access_token),
                'user': UserSerializer(user).data  # 确保包含phone/avatar等字段
            }, status=status.HTTP_200_OK)
        return Response({
            "message": "登录失败",
            "errors": serializer.errors
        }, status=status.HTTP_401_UNAUTHORIZED)

    @action(methods=['get'], detail=False)
    def profile(self, request):
        """获取当前用户信息（优化异常处理）"""
        try:
            # 强制刷新用户实例，避免缓存导致的字段缺失
            user = User.objects.get(id=request.user.id)
            serializer = self.get_serializer(user)
            return Response({
                "message": "获取用户信息成功",
                "data": serializer.data
            }, status=status.HTTP_200_OK)
        except User.DoesNotExist:
            return Response(
                {"message": "用户不存在"},
                status=status.HTTP_404_NOT_FOUND
            )
        except Exception as e:
            # 详细日志+友好提示
            import logging
            logger = logging.getLogger('django')
            logger.error(f"获取用户信息异常：{str(e)}")
            return Response(
                {"message": f"获取用户信息失败：{str(e)}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

    @action(methods=['put'], detail=False)
    def update_profile(self, request):
        """更新用户信息（支持部分更新）"""
        try:
            user = request.user
            serializer = self.get_serializer(user, data=request.data, partial=True)
            if serializer.is_valid():
                serializer.save()
                return Response({
                    "message": "更新用户信息成功",
                    "data": serializer.data
                })
            return Response({
                "message": "更新失败",
                "errors": serializer.errors
            }, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return Response(
                {"message": f"更新用户信息失败：{str(e)}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

class AddressViewSet(viewsets.ModelViewSet):
    """地址视图集（稳定版）"""
    queryset = Address.objects.all()
    serializer_class = AddressSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        """只返回当前用户的地址（优化：过滤逻辑更严谨）"""
        return Address.objects.filter(user=self.request.user).order_by('-is_default', '-updated_at')

    def perform_create(self, serializer):
        """创建地址时自动关联当前用户"""
        serializer.save(user=self.request.user)

    @action(methods=['post'], detail=True)
    def set_default(self, request, pk=None):
        """设置默认地址（原子操作，避免并发问题）"""
        try:
            address = self.get_object()
            # 使用事务确保操作原子性
            from django.db import transaction
            with transaction.atomic():
                # 取消其他默认地址
                Address.objects.filter(user=request.user, is_default=True).update(is_default=False)
                # 设置当前地址为默认
                address.is_default = True
                address.save(update_fields=['is_default', 'updated_at'])
            return Response({"message": "默认地址设置成功"}, status=status.HTTP_200_OK)
        except Address.DoesNotExist:
            return Response({"message": "地址不存在"}, status=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            return Response(
                {"message": f"设置默认地址失败：{str(e)}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

    @action(methods=['get'], detail=False)
    def default_address(self, request):
        """获取默认地址（优化：兼容无默认地址场景）"""
        try:
            address = Address.objects.get(user=request.user, is_default=True)
            serializer = self.get_serializer(address)
            return Response({
                "message": "获取默认地址成功",
                "data": serializer.data
            })
        except Address.DoesNotExist:
            # 返回空数据而非404，前端更易处理
            return Response({
                "message": "暂无默认地址",
                "data": None
            }, status=status.HTTP_200_OK)
        except Exception as e:
            return Response(
                {"message": f"获取默认地址失败：{str(e)}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )