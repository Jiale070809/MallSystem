from rest_framework import viewsets, status, permissions
from rest_framework.response import Response
from rest_framework.decorators import action
from django_filters.rest_framework import DjangoFilterBackend
from django.utils import timezone
from .models import Order, OrderItem
from .serializers import (
    OrderListSerializer, OrderDetailSerializer,
    OrderCreateSerializer, OrderItemSerializer
)


class OrderViewSet(viewsets.ModelViewSet):
    """订单视图集"""
    queryset = Order.objects.all()
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['status']

    def get_serializer_class(self):
        """根据不同动作返回不同序列化器"""
        if self.action == 'create':
            return OrderCreateSerializer
        elif self.action == 'list':
            return OrderListSerializer
        return OrderDetailSerializer

    def get_permissions(self):
        """权限控制"""
        if self.action in ['delivery', 'admin_list']:
            return [permissions.IsAdminUser()]
        return [permissions.IsAuthenticated()]

    def get_queryset(self):
        """数据权限控制"""
        user = self.request.user
        if user.is_staff:
            # 管理员可以查看所有订单
            return self.queryset
        # 普通用户只能查看自己的订单
        return self.queryset.filter(user=user)

    @action(methods=['get'], detail=False)
    def admin_list(self, request):
        """管理员订单列表"""
        queryset = self.get_queryset()
        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = OrderListSerializer(page, many=True)
            return self.get_paginated_response(serializer.data)

        serializer = OrderListSerializer(queryset, many=True)
        return Response(serializer.data)

    @action(methods=['post'], detail=True)
    def pay(self, request, pk=None):
        """模拟支付订单"""
        order = self.get_object()

        # 检查订单状态
        if order.status != 'pending_payment':
            return Response(
                {"message": "只有待支付的订单可以支付"},
                status=status.HTTP_400_BAD_REQUEST
            )

        # 更新订单状态
        order.status = 'pending_delivery'
        order.payment_time = timezone.now()
        order.save()

        return Response({
            "message": "支付成功",
            "status": order.status,
            "payment_time": order.payment_time
        })

    @action(methods=['post'], detail=True)
    def cancel(self, request, pk=None):
        """取消订单"""
        order = self.get_object()

        # 检查订单状态
        if order.status not in ['pending_payment', 'pending_delivery']:
            return Response(
                {"message": "只有待支付和待发货的订单可以取消"},
                status=status.HTTP_400_BAD_REQUEST
            )

        # 更新订单状态
        order.status = 'cancelled'
        order.cancel_time = timezone.now()
        order.save()

        # 恢复库存
        for item in order.items.all():
            if item.product:
                item.product.stock += item.quantity
                item.product.sales -= item.quantity
                item.product.save()

        return Response({
            "message": "订单已取消",
            "status": order.status,
            "cancel_time": order.cancel_time
        })

    @action(methods=['post'], detail=True)
    def delivery(self, request, pk=None):
        """商家发货"""
        order = self.get_object()

        # 检查订单状态
        if order.status != 'pending_delivery':
            return Response(
                {"message": "只有待发货的订单可以发货"},
                status=status.HTTP_400_BAD_REQUEST
            )

        # 更新订单状态
        order.status = 'pending_receipt'
        order.delivery_time = timezone.now()
        order.save()

        return Response({
            "message": "订单已发货",
            "status": order.status,
            "delivery_time": order.delivery_time
        })

    @action(methods=['post'], detail=True)
    def receive(self, request, pk=None):
        """确认收货"""
        order = self.get_object()

        # 检查订单状态
        if order.status != 'pending_receipt':
            return Response(
                {"message": "只有待收货的订单可以确认收货"},
                status=status.HTTP_400_BAD_REQUEST
            )

        # 更新订单状态
        order.status = 'completed'
        order.receipt_time = timezone.now()
        order.save()

        return Response({
            "message": "已确认收货，订单完成",
            "status": order.status,
            "receipt_time": order.receipt_time
        })

    @action(methods=['get'], detail=False)
    def statistics(self, request):
        """订单统计（管理员）"""
        if not request.user.is_staff:
            return Response(
                {"message": "无权限访问"},
                status=status.HTTP_403_FORBIDDEN
            )

        # 按状态统计订单数量
        from django.db.models import Count
        stats = Order.objects.values('status').annotate(count=Count('id'))

        # 转换为更易读的格式
        result = {}
        for stat in stats:
            status_code = stat['status']
            status_text = dict(Order.ORDER_STATUS_CHOICES).get(status_code, status_code)
            result[status_text] = stat['count']

        return Response(result)


class OrderItemViewSet(viewsets.ReadOnlyModelViewSet):
    """订单项视图集"""
    queryset = OrderItem.objects.all()
    serializer_class = OrderItemSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        """数据权限控制"""
        user = self.request.user
        if user.is_staff:
            return self.queryset
        return self.queryset.filter(order__user=user)