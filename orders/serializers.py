from rest_framework import serializers
from .models import Order, OrderItem
from users.serializers import AddressSerializer

# 订单项序列化器
class OrderItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = OrderItem
        fields = ['id', 'order', 'product', 'product_name',
                  'product_image', 'product_price', 'quantity', 'amount', 'created_at']
        read_only_fields = ['id', 'amount', 'created_at']

# 订单序列化器
class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)
    address_info = AddressSerializer(source='address', read_only=True)
    status_text = serializers.CharField(source='get_status_display', read_only=True)

    class Meta:
        model = Order
        fields = ['id', 'order_number', 'user', 'address', 'address_info',
                  'total_amount', 'status', 'status_text', 'remark',
                  'payment_time', 'delivery_time', 'receipt_time',
                  'cancel_time', 'created_at', 'updated_at', 'items']
        read_only_fields = ['id', 'order_number', 'total_amount', 'status',
                            'payment_time', 'delivery_time', 'receipt_time',
                            'cancel_time', 'created_at', 'updated_at']

# 订单状态更新序列化器
class OrderStatusSerializer(serializers.Serializer):
    status = serializers.ChoiceField(choices=Order.ORDER_STATUS_CHOICES)
    remark = serializers.CharField(required=False, allow_blank=True)