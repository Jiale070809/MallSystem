from rest_framework import serializers
from django.contrib.auth import authenticate
from .models import User, Address


class UserRegisterSerializer(serializers.ModelSerializer):
    """用户注册序列化器"""
    password2 = serializers.CharField(write_only=True, required=True, label="确认密码")

    class Meta:
        model = User
        fields = ('username', 'phone', 'password', 'password2')
        extra_kwargs = {
            'password': {'write_only': True, 'label': '密码'},
            'username': {'label': '用户名'},
            'phone': {'label': '手机号'}
        }

    def validate(self, data):
        # 验证两次密码是否一致
        if data['password'] != data['password2']:
            raise serializers.ValidationError({"password2": "两次密码输入不一致"})
        # 验证手机号格式
        if len(data['phone']) != 11 or not data['phone'].isdigit():
            raise serializers.ValidationError({"phone": "手机号格式不正确"})
        return data

    def create(self, validated_data):
        validated_data.pop('password2')
        user = User.objects.create_user(
            username=validated_data['username'],
            phone=validated_data['phone'],
            password=validated_data['password']
        )
        return user


class UserLoginSerializer(serializers.Serializer):
    """用户登录序列化器"""
    username = serializers.CharField(required=True, label="用户名/手机号")
    password = serializers.CharField(required=True, label="密码", write_only=True)

    def validate(self, data):
        username = data.get('username')
        password = data.get('password')

        # 支持手机号登录
        if username.isdigit() and len(username) == 11:
            try:
                user = User.objects.get(phone=username)
                username = user.username
            except User.DoesNotExist:
                raise serializers.ValidationError("用户不存在")

        # 验证用户密码
        user = authenticate(username=username, password=password)
        if not user:
            raise serializers.ValidationError("用户名或密码错误")

        data['user'] = user
        return data


class UserSerializer(serializers.ModelSerializer):
    """用户信息序列化器"""

    class Meta:
        model = User
        fields = ('id', 'username', 'phone', 'avatar', 'created_at')
        read_only_fields = ('created_at',)


class AddressSerializer(serializers.ModelSerializer):
    """地址序列化器"""

    class Meta:
        model = Address
        exclude = ('user', 'created_at', 'updated_at')

    def create(self, validated_data):
        user = self.context['request'].user
        address = Address.objects.create(user=user, **validated_data)
        return address

    def update(self, instance, validated_data):
        # 如果更新为默认地址，处理其他地址
        if 'is_default' in validated_data and validated_data['is_default']:
            Address.objects.filter(user=instance.user, is_default=True).update(is_default=False)
        return super().update(instance, validated_data)