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
    """用户视图集"""
    queryset = User.objects.all()  # 补充这行！
    serializer_class = UserSerializer

    def get_permissions(self):
        """根据不同动作设置权限（核心修复：明确权限逻辑）"""
        # 注册/登录：允许所有人访问
        if self.action in ['register', 'login']:
            return [permissions.AllowAny()]
        # 其他所有动作（profile/update_profile）：仅登录用户可访问
        return [permissions.IsAuthenticated()]

    @action(methods=['post'], detail=False)
    def register(self, request):
        """用户注册接口"""
        serializer = UserRegisterSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response({
                "message": "注册成功",
                "data": serializer.data
            }, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @action(methods=['post'], detail=False)
    def login(self, request):
        """用户登录接口（返回JWT Token）"""
        serializer = UserLoginSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.validated_data['user']
            refresh = RefreshToken.for_user(user)

            return Response({
                'refresh': str(refresh),
                'access': str(refresh.access_token),
                'user': UserSerializer(user).data
            }, status=status.HTTP_200_OK)  # 补充明确的200状态码
        return Response(serializer.errors, status=status.HTTP_401_UNAUTHORIZED)  # 401更符合登录失败语义

    @action(methods=['get'], detail=False, permission_classes=[permissions.IsAuthenticated])
    def profile(self, request):
        """获取当前用户信息（核心修复：显式指定权限，避免全局配置干扰）"""
        try:
            serializer = self.get_serializer(request.user)
            return Response(serializer.data, status=status.HTTP_200_OK)
        except Exception as e:
            # 增加异常捕获，避免接口崩溃
            return Response(
                {"message": f"获取用户信息失败：{str(e)}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

    @action(methods=['put'], detail=False, permission_classes=[permissions.IsAuthenticated])
    def update_profile(self, request):
        """更新用户信息（显式指定权限）"""
        serializer = self.get_serializer(request.user, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class AddressViewSet(viewsets.ModelViewSet):
    """地址视图集"""
    queryset = Address.objects.all()  # 补充这行！
    serializer_class = AddressSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        """只返回当前用户的地址"""
        return Address.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        """创建地址时自动关联当前用户"""
        serializer.save(user=self.request.user)

    @action(methods=['post'], detail=True)
    def set_default(self, request, pk=None):
        """设置默认地址（自动取消其他地址的默认状态）"""
        try:
            address = self.get_object()
            # 先将该用户的所有地址设为非默认
            Address.objects.filter(user=request.user, is_default=True).update(is_default=False)
            # 再将当前地址设为默认
            address.is_default = True
            address.save()
            return Response({"message": "默认地址设置成功"}, status=status.HTTP_200_OK)
        except Exception as e:
            return Response(
                {"message": f"设置默认地址失败：{str(e)}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

    @action(methods=['get'], detail=False)
    def default_address(self, request):
        """获取默认地址"""
        try:
            address = Address.objects.get(user=request.user, is_default=True)
            serializer = self.get_serializer(address)
            return Response(serializer.data)
        except Address.DoesNotExist:
            return Response(
                {"message": "暂无默认地址"},
                status=status.HTTP_404_NOT_FOUND
            )
        except Exception as e:
            return Response(
                {"message": f"获取默认地址失败：{str(e)}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )