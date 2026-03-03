from rest_framework import serializers
from django.contrib.auth import authenticate
from .models import User, Address


# 用户注册序列化器（优化验证逻辑）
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
        """创建用户并加密密码（修复：兼容AbstractUser的create_user）"""
        user = User.objects.create_user(
            username=validated_data['username'],
            password=validated_data['password'],  # create_user会自动加密密码
            phone=validated_data['phone'],
            email=validated_data.get('email', '')
        )
        return user


# 用户登录序列化器（核心修复：登录逻辑bug）
class UserLoginSerializer(serializers.Serializer):
    """用户登录专用序列化器（支持手机号/用户名登录）"""
    username = serializers.CharField(required=False, label="用户名/手机号")
    password = serializers.CharField(write_only=True, label="密码")

    def validate(self, attrs):
        """验证用户名/手机号 + 密码（修复逻辑bug）"""
        login_name = attrs.get('username')
        password = attrs.get('password')

        # 检查参数是否完整
        if not login_name or not password:
            raise serializers.ValidationError("用户名/手机号和密码不能为空")

        # 核心修复：先尝试用户名登录，再尝试手机号登录（原逻辑会导致user对象不完整）
        user = None
        # 1. 先按用户名/手机号查找用户（不验证密码）
        try:
            # 优先按手机号查找
            user = User.objects.get(phone=login_name)
        except User.DoesNotExist:
            # 再按用户名查找
            try:
                user = User.objects.get(username=login_name)
            except User.DoesNotExist:
                raise serializers.ValidationError("用户名/手机号或密码错误")

        # 2. 单独验证密码（确保user对象是完整的User实例）
        if not user.check_password(password):
            raise serializers.ValidationError("用户名/手机号或密码错误")

        # 3. 验证账号状态
        if not user.is_active:
            raise serializers.ValidationError("该账号已被禁用")

        attrs['user'] = user
        return attrs


# 基础用户信息序列化器（优化字段兼容性）
class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'phone', 'avatar', 'email', 'is_active', 'created_at', 'updated_at']  # 新增updated_at
        read_only_fields = ['id', 'created_at', 'updated_at']
        extra_kwargs = {
            'password': {'write_only': True},
            'avatar': {'default': ''},  # 空头像返回空字符串，避免序列化报错
            'email': {'default': ''}  # 空邮箱返回空字符串
        }


# 地址序列化器（优化空值处理）
class AddressSerializer(serializers.ModelSerializer):
    class Meta:
        model = Address
        fields = ['id', 'receiver', 'phone', 'province', 'city', 'district',
                  'detail_address', 'zip_code', 'is_default', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']
        extra_kwargs = {
            'zip_code': {'default': ''},  # 空邮编返回空字符串
        }