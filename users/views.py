from rest_framework import viewsets, permissions, status
from rest_framework.response import Response
from rest_framework.decorators import action
from rest_framework_simplejwt.tokens import RefreshToken
from django.core.cache import cache
import random
import logging
from .models import User, Address
from .serializers import (
    SmsCodeSerializer, SmsLoginSerializer, RegisterByPhoneSerializer,
    UserLoginSerializer, UserSerializer, AddressSerializer
)

logger = logging.getLogger('django')

class UserViewSet(viewsets.GenericViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer

    def get_permissions(self):
        permission_map = {
            'send_sms_code': [permissions.AllowAny()],
            'login_by_sms': [permissions.AllowAny()],
            'register_by_phone': [permissions.AllowAny()],
            'login': [permissions.AllowAny()],
            'profile': [permissions.IsAuthenticated()],
            'update_profile': [permissions.IsAuthenticated()],
        }
        return permission_map.get(self.action, [permissions.IsAuthenticated()])

    # 发送验证码
    @action(methods=['post'], detail=False)
    def send_sms_code(self, request):
        print(f"【验证码请求】手机号：{request.data.get('phone')}")
        serializer = SmsCodeSerializer(data=request.data)
        if serializer.is_valid():
            phone = serializer.validated_data['phone']
            # 检查60秒冷却
            if cache.get(f'sms_code_lock_{phone}'):
                return Response({"message": "验证码发送频繁，请60秒后重试"}, status=status.HTTP_400_BAD_REQUEST)
            # 生成4位验证码
            sms_code = ''.join(random.choices('0123456789', k=4))
            cache.set(f'sms_code_{phone}', sms_code, timeout=300)
            cache.set(f'sms_code_lock_{phone}', 'locked', timeout=60)
            print(f"【验证码生成】手机号：{phone}，验证码：{sms_code}")
            logger.info(f"向手机号 {phone} 发送4位验证码：{sms_code}")
            return Response({"message": "验证码已发送"}, status=status.HTTP_200_OK)
        print(f"【验证码发送失败】原因：{serializer.errors}")
        return Response({"message": "发送失败", "errors": serializer.errors}, status=status.HTTP_400_BAD_REQUEST)

    # 短信登录
    @action(methods=['post'], detail=False)
    def login_by_sms(self, request):
        print(f"【短信登录请求】数据：{request.data}")
        serializer = SmsLoginSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.validated_data['user']
            refresh = RefreshToken.for_user(user)
            print(f"【短信登录成功】用户：{user.phone}")
            return Response({
                'refresh': str(refresh),
                'access': str(refresh.access_token),
                'user': UserSerializer(user).data
            }, status=status.HTTP_200_OK)
        print(f"【短信登录失败】原因：{serializer.errors}")
        return Response({"message": "登录失败", "errors": serializer.errors}, status=status.HTTP_400_BAD_REQUEST)

    # 手机号注册
    @action(methods=['post'], detail=False)
    def register_by_phone(self, request):
        print(f"【注册请求】数据：{request.data}")
        serializer = RegisterByPhoneSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            refresh = RefreshToken.for_user(user)
            print(f"【注册成功】用户：{user.phone}")
            return Response({
                "message": "注册成功",
                "data": {
                    "user": UserSerializer(user).data,
                    "refresh": str(refresh),
                    "access": str(refresh.access_token)
                }
            }, status=status.HTTP_201_CREATED)
        print(f"【注册失败】原因：{serializer.errors}")
        return Response({"message": "注册失败", "errors": serializer.errors}, status=status.HTTP_400_BAD_REQUEST)

    # 密码登录
    @action(methods=['post'], detail=False)
    def login(self, request):
        print(f"【密码登录请求】数据：{request.data}")
        serializer = UserLoginSerializer(data=request.data)
        if serializer.is_valid():
            user = serializer.validated_data['user']
            refresh = RefreshToken.for_user(user)
            print(f"【密码登录成功】用户：{user.username}/{user.phone}")
            return Response({
                'refresh': str(refresh),
                'access': str(refresh.access_token),
                'user': UserSerializer(user).data
            }, status=status.HTTP_200_OK)
        print(f"【密码登录失败】原因：{serializer.errors}")
        return Response({"message": "登录失败", "errors": serializer.errors}, status=status.HTTP_401_UNAUTHORIZED)

    # 获取用户信息
    @action(methods=['get'], detail=False)
    def profile(self, request):
        try:
            user = User.objects.get(id=request.user.id)
            serializer = self.get_serializer(user)
            return Response({
                "message": "获取用户信息成功",
                "data": serializer.data
            }, status=status.HTTP_200_OK)
        except User.DoesNotExist:
            return Response({"message": "用户不存在"}, status=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            logger.error(f"获取用户信息异常：{str(e)}")
            return Response({"message": f"获取用户信息失败：{str(e)}"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    # 更新用户信息
    @action(methods=['put'], detail=False)
    def update_profile(self, request):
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
            return Response({"message": f"更新用户信息失败：{str(e)}"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

# 地址视图集
class AddressViewSet(viewsets.ModelViewSet):
    queryset = Address.objects.all()
    serializer_class = AddressSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        return Address.objects.filter(user=self.request.user).order_by('-is_default', '-updated_at')

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)

    @action(methods=['post'], detail=True)
    def set_default(self, request, pk=None):
        try:
            address = self.get_object()
            from django.db import transaction
            with transaction.atomic():
                Address.objects.filter(user=request.user, is_default=True).update(is_default=False)
                address.is_default = True
                address.save(update_fields=['is_default', 'updated_at'])
            return Response({"message": "默认地址设置成功"}, status=status.HTTP_200_OK)
        except Address.DoesNotExist:
            return Response({"message": "地址不存在"}, status=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            return Response({"message": f"设置默认地址失败：{str(e)}"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    @action(methods=['get'], detail=False)
    def default_address(self, request):
        try:
            address = Address.objects.get(user=request.user, is_default=True)
            serializer = self.get_serializer(address)
            return Response({"message": "获取默认地址成功", "data": serializer.data})
        except Address.DoesNotExist:
            return Response({"message": "暂无默认地址", "data": None}, status=status.HTTP_200_OK)
        except Exception as e:
            return Response({"message": f"获取默认地址失败：{str(e)}"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)