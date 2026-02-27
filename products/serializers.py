from rest_framework import serializers
from .models import Category, Product, ProductImage, Banner, Message

# 分类序列化器
class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ['id', 'name', 'parent', 'level', 'is_active', 'sort', 'created_at']
        read_only_fields = ['id', 'level', 'created_at']

# 商品图片序列化器
class ProductImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductImage
        fields = ['id', 'product', 'image', 'sort', 'created_at']
        read_only_fields = ['id', 'created_at']

# 商品序列化器
class ProductSerializer(serializers.ModelSerializer):
    images = ProductImageSerializer(many=True, read_only=True)
    category_name = serializers.CharField(source='category.name', read_only=True)
    total_sales = serializers.IntegerField(source='sales', read_only=True)  # 兼容销量字段

    class Meta:
        model = Product
        fields = ['id', 'name', 'category', 'category_name', 'price', 'original_price',
                  'stock', 'sales', 'total_sales', 'description', 'cover_image',
                  'is_hot', 'is_on_sale', 'created_at', 'updated_at', 'images']
        read_only_fields = ['id', 'sales', 'created_at', 'updated_at']

# 轮播图序列化器
class BannerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Banner
        fields = ['id', 'title', 'image', 'link', 'sort', 'is_active', 'created_at']
        read_only_fields = ['id', 'created_at']

# 客服消息序列化器
class MessageSerializer(serializers.ModelSerializer):
    user_name = serializers.CharField(source='user.username', read_only=True)
    product_name = serializers.CharField(source='product.name', read_only=True)

    class Meta:
        model = Message
        fields = ['id', 'user', 'user_name', 'product', 'product_name',
                  'content', 'message_type', 'is_read', 'created_at']
        read_only_fields = ['id', 'is_read', 'created_at']

# 商品搜索序列化器（复用 ProductSerializer，仅用于搜索过滤）
class ProductSearchSerializer(serializers.ModelSerializer):
    class Meta:
        model = Product
        fields = ['id', 'name', 'price', 'cover_image', 'is_on_sale']