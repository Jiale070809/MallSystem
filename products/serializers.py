from rest_framework import serializers
from .models import Category, Product, ProductImage, Banner, Message

class CategorySerializer(serializers.ModelSerializer):
    """分类序列化器"""
    children = serializers.SerializerMethodField()

    class Meta:
        model = Category
        fields = '__all__'
        read_only_fields = ('created_at', 'updated_at', 'level')

    def get_children(self, obj):
        """递归获取子分类"""
        if obj.children.exists():
            return CategorySerializer(obj.children.filter(is_active=True), many=True).data
        return []

class ProductImageSerializer(serializers.ModelSerializer):
    """商品图片序列化器"""
    class Meta:
        model = ProductImage
        fields = ('id', 'image', 'sort')
        read_only_fields = ('created_at',)

class ProductListSerializer(serializers.ModelSerializer):
    """商品列表序列化器"""
    category_name = serializers.CharField(source='category.name', read_only=True)

    class Meta:
        model = Product
        fields = (
            'id', 'name', 'price', 'original_price',
            'cover_image', 'category_name', 'is_hot',
            'is_on_sale', 'sales'
        )

class ProductDetailSerializer(serializers.ModelSerializer):
    """商品详情序列化器"""
    category_name = serializers.CharField(source='category.name', read_only=True)
    images = ProductImageSerializer(many=True, read_only=True)

    class Meta:
        model = Product
        fields = '__all__'
        read_only_fields = ('created_at', 'updated_at', 'sales')

class BannerSerializer(serializers.ModelSerializer):
    """轮播图序列化器"""
    class Meta:
        model = Banner
        fields = '__all__'
        read_only_fields = ('created_at', 'updated_at')

class MessageSerializer(serializers.ModelSerializer):
    """客服消息序列化器"""
    username = serializers.CharField(source='user.username', read_only=True)
    product_name = serializers.CharField(source='product.name', read_only=True)

    class Meta:
        model = Message
        fields = (
            'id', 'user', 'product', 'content', 'message_type',
            'is_read', 'created_at', 'username', 'product_name'
        )
        read_only_fields = ('user', 'created_at', 'username', 'product_name')

    def create(self, validated_data):
        user = self.context['request'].user
        message = Message.objects.create(user=user,** validated_data)
        return message