# 补充所有必要导入（匹配你的代码结构）
from rest_framework import viewsets, status, permissions
from rest_framework.response import Response
from rest_framework.decorators import action
from django.db.models import Sum, F, DecimalField
from django.db.models.functions import Coalesce
from .models import CartItem
from .serializers import CartItemSerializer, CartSummarySerializer
from products.models import Product  # 导入商品模型用于库存检查


class CartItemViewSet(viewsets.ModelViewSet):
    """购物车项视图集（完全匹配你的代码逻辑）"""
    queryset = CartItem.objects.all()
    serializer_class = CartItemSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        """只返回当前用户的购物车项"""
        return CartItem.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        """创建购物车项时自动关联当前用户 + 基础验证"""
        product_id = serializer.validated_data.get('product_id') or serializer.validated_data.get('product').id
        quantity = serializer.validated_data['quantity']
        product = Product.objects.get(id=product_id)

        # 基础库存检查（和你原有逻辑一致）
        if quantity > product.stock:
            from rest_framework import serializers
            raise serializers.ValidationError({"message": "库存不足"})

        # 自动关联当前用户
        serializer.save(user=self.request.user)

    @action(methods=['get'], detail=False)
    def summary(self, request):
        """获取购物车汇总信息（完全保留你的计算逻辑）"""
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
        """全选购物车（保留你的逻辑）"""
        self.get_queryset().update(selected=True)
        return Response({"message": "已全选购物车商品"})

    @action(methods=['post'], detail=False)
    def unselect_all(self, request):
        """取消全选（保留你的逻辑）"""
        self.get_queryset().update(selected=False)
        return Response({"message": "已取消全选"})

    @action(methods=['post'], detail=True)
    def update_quantity(self, request, pk=None):
        """更新商品数量（完善错误提示）"""
        cart_item = self.get_object()
        quantity = request.data.get('quantity')

        # 验证数量格式
        if not quantity or not isinstance(quantity, int) or quantity <= 0:
            return Response(
                {"message": "数量必须是正整数"},
                status=status.HTTP_400_BAD_REQUEST
            )

        # 检查库存（匹配原有模型的 stock 字段）
        if quantity > cart_item.product.stock:
            return Response(
                {"message": f"库存不足，当前库存：{cart_item.product.stock}"},
                status=status.HTTP_400_BAD_REQUEST
            )

        cart_item.quantity = quantity
        cart_item.save()

        serializer = self.get_serializer(cart_item)
        return Response(serializer.data)

    @action(methods=['post'], detail=True)
    def toggle_select(self, request, pk=None):
        """切换选中状态（保留你的逻辑）"""
        cart_item = self.get_object()
        cart_item.selected = not cart_item.selected
        cart_item.save()

        serializer = self.get_serializer(cart_item)
        return Response(serializer.data)

    @action(methods=['get'], detail=False)
    def selected_items(self, request):
        """获取选中的购物车项（保留你的逻辑）"""
        items = self.get_queryset().filter(selected=True)
        serializer = self.get_serializer(items, many=True)
        return Response(serializer.data)