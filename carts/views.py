from rest_framework import viewsets, status, permissions
from rest_framework.response import Response
from rest_framework.decorators import action
from django.db.models import Sum, F, DecimalField
from django.db.models.functions import Coalesce
from .models import CartItem
from .serializers import CartItemSerializer, CartSummarySerializer


class CartItemViewSet(viewsets.ModelViewSet):
    """购物车项视图集"""
    serializer_class = CartItemSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        """只返回当前用户的购物车项"""
        return CartItem.objects.filter(user=self.request.user)

    @action(methods=['get'], detail=False)
    def summary(self, request):
        """获取购物车汇总信息"""
        cart_items = self.get_queryset()

        # 计算总数量和总金额
        total_items = cart_items.aggregate(
            count=Coalesce(Sum('quantity'), 0)
        )['count']

        total_price = cart_items.aggregate(
            sum=Coalesce(
                Sum(F('quantity') * F('product__price'), output_field=DecimalField()),
                0
            )
        )['sum']

        # 计算选中商品的数量和金额
        selected_items = cart_items.filter(selected=True).aggregate(
            count=Coalesce(Sum('quantity'), 0)
        )['count']

        selected_price = cart_items.filter(selected=True).aggregate(
            sum=Coalesce(
                Sum(F('quantity') * F('product__price'), output_field=DecimalField()),
                0
            )
        )['sum']

        # 序列化汇总数据
        summary_data = {
            'total_items': total_items,
            'total_price': total_price,
            'selected_items': selected_items,
            'selected_price': selected_price
        }

        serializer = CartSummarySerializer(summary_data)
        return Response(serializer.data)

    @action(methods=['post'], detail=False)
    def select_all(self, request):
        """全选购物车"""
        self.get_queryset().update(selected=True)
        return Response({"message": "已全选购物车商品"})

    @action(methods=['post'], detail=False)
    def unselect_all(self, request):
        """取消全选"""
        self.get_queryset().update(selected=False)
        return Response({"message": "已取消全选"})

    @action(methods=['post'], detail=True)
    def update_quantity(self, request, pk=None):
        """更新商品数量"""
        cart_item = self.get_object()
        quantity = request.data.get('quantity')

        if not quantity or not isinstance(quantity, int) or quantity <= 0:
            return Response(
                {"message": "数量必须是正整数"},
                status=status.HTTP_400_BAD_REQUEST
            )

        # 检查库存
        if quantity > cart_item.product.stock:
            return Response(
                {"message": "库存不足"},
                status=status.HTTP_400_BAD_REQUEST
            )

        cart_item.quantity = quantity
        cart_item.save()

        serializer = self.get_serializer(cart_item)
        return Response(serializer.data)

    @action(methods=['post'], detail=True)
    def toggle_select(self, request, pk=None):
        """切换选中状态"""
        cart_item = self.get_object()
        cart_item.selected = not cart_item.selected
        cart_item.save()

        serializer = self.get_serializer(cart_item)
        return Response(serializer.data)

    @action(methods=['get'], detail=False)
    def selected_items(self, request):
        """获取选中的购物车项"""
        items = self.get_queryset().filter(selected=True)
        serializer = self.get_serializer(items, many=True)
        return Response(serializer.data)