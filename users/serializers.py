from rest_framework import serializers
from django.contrib.auth import authenticate
from django.core.cache import cache
from .models import User, Address


# 验证码序列化器
class SmsCodeSerializer(serializers.Serializer):
    phone = serializers.CharField(max_length=11, min_length=11)

    def validate_phone(self, phone):
        # 手机号格式验证
        import re
        if not re.match(r'^1[3-9]\d{9}$', phone):
            raise serializers.ValidationError("手机号格式错误")
        return phone


# 短信登录序列化器
class SmsLoginSerializer(serializers.Serializer):
    phone = serializers.CharField(max_length=11, min_length=11)
    code = serializers.CharField(max_length=4, min_length=4)

    def validate(self, attrs):
        phone = attrs.get('phone')
        code = attrs.get('code')

        # 验证验证码
        cache_code = cache.get(f'sms_code_{phone}')
        if not cache_code:
            raise serializers.ValidationError("验证码已过期")
        if cache_code != code:
            raise serializers.ValidationError("验证码错误")

        # 获取或创建用户
        try:
            user = User.objects.get(phone=phone)
        except User.DoesNotExist:
            # 自动注册（短信登录时如果用户不存在）
            user = User.objects.create_user(
                username=phone,
                phone=phone,
                password=None  # 短信登录用户无密码
            )

        attrs['user'] = user
        return attrs


# 手机号注册序列化器
class RegisterByPhoneSerializer(serializers.Serializer):
    phone = serializers.CharField(max_length=11, min_length=11)
    code = serializers.CharField(max_length=4, min_length=4)

    def validate(self, attrs):
        phone = attrs.get('phone')
        code = attrs.get('code')

        # 验证手机号格式
        import re
        if not re.match(r'^1[3-9]\d{9}$', phone):
            raise serializers.ValidationError({"phone": ["手机号格式错误"]})

        # 验证验证码
        cache_code = cache.get(f'sms_code_{phone}')
        if not cache_code:
            raise serializers.ValidationError({"code": ["验证码已过期"]})
        if cache_code != code:
            raise serializers.ValidationError({"code": ["验证码错误"]})

        # 检查用户是否已存在
        if User.objects.filter(phone=phone).exists():
            raise serializers.ValidationError({"phone": ["该手机号已注册"]})

        return attrs

    def create(self, validated_data):
        phone = validated_data.get('phone')
        # 创建用户（用户名=手机号，无密码）
        user = User.objects.create_user(
            username=phone,
            phone=phone,
            password=None
        )
        # 清除验证码缓存
        cache.delete(f'sms_code_{phone}')
        cache.delete(f'sms_code_lock_{phone}')
        return user


# 密码登录序列化器
class UserLoginSerializer(serializers.Serializer):
    username = serializers.CharField()
    password = serializers.CharField()

    def validate(self, attrs):
        username = attrs.get('username')
        password = attrs.get('password')

        # 支持手机号/用户名登录
        user = authenticate(username=username, password=password)
        if not user:
            # 尝试用手机号查找
            try:
                user_obj = User.objects.get(phone=username)
                user = authenticate(username=user_obj.username, password=password)
            except User.DoesNotExist:
                raise serializers.ValidationError("用户名/手机号或密码错误")

        if not user:
            raise serializers.ValidationError("用户名/手机号或密码错误")

        attrs['user'] = user
        return attrs


# 用户信息序列化器
class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ('id', 'username', 'phone', 'email', 'date_joined')
        read_only_fields = ('id', 'date_joined')


# 地址序列化器
class AddressSerializer(serializers.ModelSerializer):
    class Meta:
        model = Address
        fields = ('id', 'user', 'name', 'phone', 'province', 'city', 'district', 'detail', 'is_default', 'updated_at')
        read_only_fields = ('id', 'user', 'updated_at')