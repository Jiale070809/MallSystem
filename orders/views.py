from rest_framework import viewsets, status, permissions
from rest_framework.response import Response
from rest_framework.decorators import action
from django.utils import timezone

from . import models
from .models import Order, OrderItem
from .serializers import OrderSerializer, OrderStatusSerializer, OrderItemSerializer
from carts.models import CartItem
from products.models import Product


class OrderViewSet(viewsets.ModelViewSet):
    """订单视图集"""
    queryset = Order.objects.all()
    serializer_class = OrderSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        """只返回当前用户的订单"""
        queryset = Order.objects.filter(user=self.request.user)
        # 支持按状态筛选
        status = self.request.query_params.get('status')
        if status:
            queryset = queryset.filter(status=status)
        return queryset

    def create(self, request, *args, **kwargs):
        """创建订单（从购物车选中项生成）"""
        # 1. 验证购物车选中项
        cart_items = CartItem.objects.filter(user=request.user, selected=True)
        if not cart_items:
            return Response(
                {"message": "请选择要结算的商品"},
                status=status.HTTP_400_BAD_REQUEST
            )

        # 2. 验证收货地址
        address_id = request.data.get('address')
        if not address_id:
            return Response(
                {"message": "请选择收货地址"},
                status=status.HTTP_400_BAD_REQUEST
            )

        # 3. 检查库存并计算总金额
        total_amount = 0
        for item in cart_items:
            if item.quantity > item.product.stock:
                return Response(
                    {"message": f"商品【{item.product.name}】库存不足"},
                    status=status.HTTP_400_BAD_REQUEST
                )
            total_amount += item.quantity * item.product.price

        # 4. 创建订单
        order = Order.objects.create(
            user=request.user,
            address_id=address_id,
            total_amount=total_amount,
            status='pending_payment',
            remark=request.data.get('remark', '')
        )

        # 5. 创建订单项并扣减库存
        for item in cart_items:
            OrderItem.objects.create(
                order=order,
                product=item.product,
                product_name=item.product.name,
                product_image=item.product.cover_image,
                product_price=item.product.price,
                quantity=item.quantity,
                amount=item.quantity * item.product.price
            )
            # 扣减库存
            product = item.product
            product.stock -= item.quantity
            product.sales += item.quantity
            product.save()

        # 6. 清空选中的购物车项
        cart_items.delete()

        return Response(
            self.get_serializer(order).data,
            status=status.HTTP_201_CREATED
        )

    @action(methods=['post'], detail=True)
    def pay(self, request, pk=None):
        """订单支付（更新支付状态）"""
        order = self.get_object()
        if order.status != 'pending_payment':
            return Response(
                {"message": "仅待支付订单可支付"},
                status=status.HTTP_400_BAD_REQUEST
            )

        order.status = 'paid'
        order.payment_time = timezone.now()
        order.save()
        return Response({"message": "支付成功", "status": order.status})

    @action(methods=['post'], detail=True)
    def deliver(self, request, pk=None):
        """订单发货（仅管理员可操作）"""
        if not request.user.is_staff:
            return Response(
                {"message": "仅管理员可操作"},
                status=status.HTTP_403_FORBIDDEN
            )

        order = self.get_object()
        if order.status != 'paid':
            return Response(
                {"message": "仅已支付订单可发货"},
                status=status.HTTP_400_BAD_REQUEST
            )

        order.status = 'shipped'
        order.delivery_time = timezone.now()
        order.save()
        return Response({"message": "发货成功", "status": order.status})

    @action(methods=['post'], detail=True)
    def receive(self, request, pk=None):
        """确认收货"""
        order = self.get_object()
        if order.status != 'shipped':
            return Response(
                {"message": "仅已发货订单可确认收货"},
                status=status.HTTP_400_BAD_REQUEST
            )

        order.status = 'completed'
        order.receipt_time = timezone.now()
        order.save()
        return Response({"message": "确认收货成功", "status": order.status})

    @action(methods=['post'], detail=True)
    def cancel(self, request, pk=None):
        """取消订单"""
        order = self.get_object()
        if order.status not in ['pending_payment']:
            return Response(
                {"message": "仅待支付订单可取消"},
                status=status.HTTP_400_BAD_REQUEST
            )

        order.status = 'cancelled'
        order.cancel_time = timezone.now()
        order.save()
        # 恢复库存
        for item in order.items.all():
            product = item.product
            product.stock += item.quantity
            product.sales -= item.quantity
            product.save()

        return Response({"message": "订单已取消", "status": order.status})

    @action(methods=['get'], detail=False)
    def stats(self, request):
        """订单统计（仅管理员可操作）"""
        if not request.user.is_staff:
            return Response(
                {"message": "仅管理员可查看统计"},
                status=status.HTTP_403_FORBIDDEN
            )

        total_orders = Order.objects.count()
        total_amount = Order.objects.aggregate(
            sum=models.Sum('total_amount')
        )['sum'] or 0

        stats = {
            'total_orders': total_orders,
            'total_amount': total_amount,
            'pending_payment': Order.objects.filter(status='pending_payment').count(),
            'paid': Order.objects.filter(status='paid').count(),
            'shipped': Order.objects.filter(status='shipped').count(),
            'completed': Order.objects.filter(status='completed').count(),
            'cancelled': Order.objects.filter(status='cancelled').count()
        }
        return Response(stats)


# 订单项视图集（只读）
class OrderItemViewSet(viewsets.ReadOnlyModelViewSet):
    """订单项视图集（仅支持只读）"""
    queryset = OrderItem.objects.all()
    serializer_class = OrderItemSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        """只返回当前用户的订单项"""
        return OrderItem.objects.filter(order__user=self.request.user)