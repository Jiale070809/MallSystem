from rest_framework import serializers
from .models import CartItem
from products.models import Product
from products.serializers import ProductSerializer  # 复用商品序列化器

# 购物车项序列化器（匹配 CartItem 模型）
class CartItemSerializer(serializers.ModelSerializer):
    """购物车项基础序列化器"""
    # 嵌套显示商品详情（无需前端传完整商品信息）
    product = ProductSerializer(read_only=True)
    # 仅用于创建/更新时传商品ID
    product_id = serializers.IntegerField(write_only=True)
    # 自动计算小计金额（基于 quantity * product__price）
    total_price = serializers.SerializerMethodField()

    class Meta:
        model = CartItem
        fields = ['id', 'user', 'product', 'product_id', 'quantity',
                  'selected', 'total_price', 'created_at', 'updated_at']
        read_only_fields = ['id', 'user', 'total_price', 'created_at', 'updated_at']

    def get_total_price(self, obj):
        """计算单个购物车项的小计金额"""
        return obj.quantity * obj.product.price

    def validate_product_id(self, value):
        """验证商品ID是否存在"""
        if not Product.objects.filter(id=value).exists():
            raise serializers.ValidationError("该商品不存在")
        return value

    def validate_quantity(self, value):
        """验证数量为正整数"""
        if value <= 0:
            raise serializers.ValidationError("数量必须是正整数")
        return value

# 购物车汇总序列化器（你代码中引用的 CartSummarySerializer）
class CartSummarySerializer(serializers.Serializer):
    """购物车汇总信息序列化器"""
    total_items = serializers.IntegerField(label="商品总数量")
    total_price = serializers.DecimalField(max_digits=10, decimal_places=2, label="商品总金额")
    selected_items = serializers.IntegerField(label="选中商品数量")
    selected_price = serializers.DecimalField(max_digits=10, decimal_places=2, label="选中商品金额")