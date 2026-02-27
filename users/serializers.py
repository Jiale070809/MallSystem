from rest_framework import serializers
from django.contrib.auth import authenticate
from .models import User, Address


# 用户注册序列化器
class UserRegisterSerializer(serializers.ModelSerializer):
    """用户注册专用序列化器"""
    password = serializers.CharField(write_only=True, min_length=6, label="密码")
    password_confirm = serializers.CharField(write_only=True, label="确认密码")

    class Meta:
        model = User
        fields = ['username', 'phone', 'password', 'password_confirm', 'email']
        extra_kwargs = {
            'phone': {'required': True},
            'username': {'required': True},
        }

    def validate(self, attrs):
        """验证密码一致性 + 手机号唯一性"""
        # 检查密码是否一致
        if attrs['password'] != attrs['password_confirm']:
            raise serializers.ValidationError("两次输入的密码不一致")
        # 检查手机号是否已存在
        if User.objects.filter(phone=attrs['phone']).exists():
            raise serializers.ValidationError("该手机号已注册")
        # 移除确认密码字段（无需存入数据库）
        attrs.pop('password_confirm')
        return attrs

    def create(self, validated_data):
        """创建用户并加密密码"""
        user = User.objects.create_user(
            username=validated_data['username'],
            phone=validated_data['phone'],
            email=validated_data.get('email', ''),
            password=validated_data['password']
        )
        return user


# 用户登录序列化器
class UserLoginSerializer(serializers.Serializer):
    """用户登录专用序列化器（支持手机号/用户名登录）"""
    username = serializers.CharField(required=False, label="用户名/手机号")
    password = serializers.CharField(write_only=True, label="密码")

    def validate(self, attrs):
        """验证用户名/手机号 + 密码"""
        login_name = attrs.get('username')
        password = attrs.get('password')

        # 检查参数是否完整
        if not login_name or not password:
            raise serializers.ValidationError("用户名/手机号和密码不能为空")

        # 支持手机号或用户名登录
        try:
            # 先按手机号查找
            user = User.objects.get(phone=login_name)
        except User.DoesNotExist:
            # 再按用户名查找
            user = authenticate(username=login_name, password=password)

        # 验证用户是否存在 + 密码是否正确
        if not user:
            raise serializers.ValidationError("用户名/手机号或密码错误")
        if not user.is_active:
            raise serializers.ValidationError("该账号已被禁用")

        attrs['user'] = user
        return attrs


# 基础用户信息序列化器（原有）
class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'phone', 'avatar', 'email', 'is_active', 'created_at']
        read_only_fields = ['id', 'created_at']
        extra_kwargs = {
            'password': {'write_only': True},
        }


# 地址序列化器（原有）
class AddressSerializer(serializers.ModelSerializer):
    class Meta:
        model = Address
        fields = ['id', 'receiver', 'phone', 'province', 'city', 'district',
                  'detail_address', 'zip_code', 'is_default', 'created_at']
        read_only_fields = ['id', 'created_at']