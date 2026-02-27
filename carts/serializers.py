from rest_framework import serializers
from .models import CartItem
from products.serializers import ProductListSerializer


class CartItemSerializer(serializers.ModelSerializer):
    """购物车项序列化器"""
    product = ProductListSerializer(read_only=True)
    product_id = serializers.IntegerField(write_only=True)
    total_price = serializers.DecimalField(
        max_digits=10,
        decimal_places=2,
        read_only=True
    )

    class Meta:
        model = CartItem
        fields = (
            'id', 'product', 'product_id', 'quantity',
            'selected', 'created_at', 'updated_at', 'total_price'
        )
        read_only_fields = ('user', 'created_at', 'updated_at', 'total_price')

    def create(self, validated_data):
        user = self.context['request'].user
        product_id = validated_data.pop('product_id')

        # 检查商品是否存在且上架
        from products.models import Product
        try:
            product = Product.objects.get(id=product_id, is_on_sale=True)
        except Product.DoesNotExist:
            raise serializers.ValidationError({"product_id": "商品不存在或已下架"})

        # 检查库存
        if validated_data.get('quantity', 1) > product.stock:
            raise serializers.ValidationError({"quantity": "库存不足"})

        # 检查是否已存在购物车项
        cart_item, created = CartItem.objects.get_or_create(
            user=user,
            product=product,
            defaults=validated_data
        )

        # 如果已存在，更新数量
        if not created:
            cart_item.quantity += validated_data.get('quantity', 1)
            # 再次检查库存
            if cart_item.quantity > product.stock:
                raise serializers.ValidationError({"quantity": "库存不足"})
            cart_item.save()

        return cart_item

    def update(self, instance, validated_data):
        # 检查库存
        if 'quantity' in validated_data:
            if validated_data['quantity'] > instance.product.stock:
                raise serializers.ValidationError({"quantity": "库存不足"})

        return super().update(instance, validated_data)


class CartSummarySerializer(serializers.Serializer):
    """购物车汇总序列化器"""
    total_items = serializers.IntegerField()
    total_price = serializers.DecimalField(max_digits=10, decimal_places=2)
    selected_items = serializers.IntegerField()
    selected_price = serializers.DecimalField(max_digits=10, decimal_places=2)