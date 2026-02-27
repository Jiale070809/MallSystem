from rest_framework import serializers
from .models import Order, OrderItem
from users.serializers import AddressSerializer


class OrderItemSerializer(serializers.ModelSerializer):
    """订单项序列化器"""

    class Meta:
        model = OrderItem
        fields = '__all__'
        read_only_fields = ('created_at',)


class OrderListSerializer(serializers.ModelSerializer):
    """订单列表序列化器"""
    status_text = serializers.CharField(source='get_status_display', read_only=True)

    class Meta:
        model = Order
        fields = (
            'id', 'order_number', 'total_amount', 'status',
            'status_text', 'created_at', 'payment_time'
        )


class OrderDetailSerializer(serializers.ModelSerializer):
    """订单详情序列化器"""
    status_text = serializers.CharField(source='get_status_display', read_only=True)
    address = AddressSerializer(read_only=True)
    address_id = serializers.IntegerField(write_only=True)
    items = OrderItemSerializer(many=True, read_only=True)

    class Meta:
        model = Order
        fields = '__all__'
        read_only_fields = (
            'user', 'order_number', 'total_amount', 'status',
            'payment_time', 'delivery_time', 'receipt_time',
            'cancel_time', 'created_at', 'updated_at', 'status_text'
        )


class OrderCreateSerializer(serializers.ModelSerializer):
    """创建订单序列化器"""
    address_id = serializers.IntegerField(required=True)
    cart_item_ids = serializers.ListField(
        child=serializers.IntegerField(),
        required=True,
        write_only=True
    )

    class Meta:
        model = Order
        fields = ('address_id', 'cart_item_ids', 'remark')
        read_only_fields = ('user',)

    def validate(self, data):
        user = self.context['request'].user
        address_id = data.get('address_id')
        cart_item_ids = data.get('cart_item_ids')

        # 验证地址
        try:
            from users.models import Address
            address = Address.objects.get(id=address_id, user=user)
            data['address'] = address
        except Address.DoesNotExist:
            raise serializers.ValidationError({"address_id": "地址不存在"})

        # 验证购物车项
        from carts.models import CartItem
        cart_items = CartItem.objects.filter(id__in=cart_item_ids, user=user, selected=True)

        if not cart_items.exists():
            raise serializers.ValidationError({"cart_item_ids": "购物车项不存在或未选中"})

        # 检查库存
        for item in cart_items:
            if item.quantity > item.product.stock:
                raise serializers.ValidationError({
                    "stock": f"{item.product.name} 库存不足"
                })

        data['cart_items'] = cart_items
        return data

    def create(self, validated_data):
        user = self.context['request'].user
        cart_items = validated_data.pop('cart_items')
        address = validated_data.pop('address')
        remark = validated_data.pop('remark', '')

        # 计算总金额
        total_amount = sum(item.total_price for item in cart_items)

        # 创建订单
        order = Order.objects.create(
            user=user,
            address=address,
            total_amount=total_amount,
            remark=remark,
            status='pending_payment'
        )

        # 创建订单项
        from products.models import Product
        for item in cart_items:
            product = item.product

            OrderItem.objects.create(
                order=order,
                product=product,
                product_name=product.name,
                product_image=product.cover_image.url if product.cover_image else '',
                product_price=product.price,
                quantity=item.quantity,
                amount=item.total_price
            )

            # 扣减库存，增加销量
            product.stock -= item.quantity
            product.sales += item.quantity
            product.save()

            # 删除购物车项
            item.delete()

        return order