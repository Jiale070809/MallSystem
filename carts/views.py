# carts/views.py 完整修复版（替换原有文件）
from rest_framework import viewsets, status, permissions
from rest_framework.response import Response
from rest_framework.decorators import action
from django.db.models import Sum, F, DecimalField
from django.db.models.functions import Coalesce
from .models import CartItem
from .serializers import CartItemSerializer, CartSummarySerializer
from products.models import Product
from users.models import User  # 导入自定义User模型
import logging

logger = logging.getLogger(__name__)


class CartItemViewSet(viewsets.ModelViewSet):
    """购物车项视图集（修复用户认证问题）"""
    queryset = CartItem.objects.all()
    serializer_class = CartItemSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        """修复：手动获取正确的User实例"""
        # 核心修复：兼容JWT返回的user是字符串/ID的情况
        user = self.request.user
        if isinstance(user, str):
            # 如果user是用户名（如test01），手动查询User实例
            user = User.objects.get(username=user)
        elif hasattr(user, 'id') and not isinstance(user, User):
            # 如果user是内置User对象，按ID查询自定义User
            user = User.objects.get(id=user.id)

        # 正确过滤当前用户的购物车
        return CartItem.objects.filter(user=user).select_related('product')

    def perform_create(self, serializer):
        """创建购物车项时自动关联当前用户"""
        try:
            # 同样修复用户实例
            user = self.request.user
            if isinstance(user, str):
                user = User.objects.get(username=user)
            elif hasattr(user, 'id') and not isinstance(user, User):
                user = User.objects.get(id=user.id)

            product_id = serializer.validated_data['product_id']
            quantity = serializer.validated_data['quantity']
            product = Product.objects.get(id=product_id)

            if quantity > product.stock:
                from rest_framework import serializers
                raise serializers.ValidationError({
                    "message": f"库存不足，当前库存：{product.stock}，请求数量：{quantity}"
                })

            serializer.save(user=user, product=product)
        except Exception as e:
            logger.error(f"创建购物车项失败: {str(e)}", exc_info=True)
            raise serializers.ValidationError(f"创建购物车项失败：{str(e)}")

    @action(methods=['get'], detail=False)
    def summary(self, request):
        """获取购物车汇总（修复用户实例）"""
        try:
            # 修复用户实例
            user = request.user
            if isinstance(user, str):
                user = User.objects.get(username=user)
            elif hasattr(user, 'id') and not isinstance(user, User):
                user = User.objects.get(id=user.id)

            cart_items = CartItem.objects.filter(user=user).select_related('product')

            total_items = cart_items.aggregate(count=Coalesce(Sum('quantity'), 0))['count']
            total_price = cart_items.aggregate(
                sum=Coalesce(Sum(F('quantity') * F('product__price'), output_field=DecimalField()), 0))['sum']
            selected_items = cart_items.filter(selected=True).aggregate(count=Coalesce(Sum('quantity'), 0))['count']
            selected_price = cart_items.filter(selected=True).aggregate(
                sum=Coalesce(Sum(F('quantity') * F('product__price'), output_field=DecimalField()), 0))['sum']

            summary_data = {
                'total_items': total_items,
                'total_price': total_price,
                'selected_items': selected_items,
                'selected_price': selected_price
            }

            serializer = CartSummarySerializer(summary_data)
            return Response({
                "message": "获取购物车汇总成功",
                "data": serializer.data
            }, status=status.HTTP_200_OK)
        except Exception as e:
            logger.error(f"获取购物车汇总失败: {str(e)}", exc_info=True)
            return Response({
                "message": f"获取购物车汇总失败：{str(e)}",
                "data": {}
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    # 以下方法保留原有逻辑，无需修改
    @action(methods=['post'], detail=False)
    def select_all(self, request):
        try:
            user = request.user
            if isinstance(user, str):
                user = User.objects.get(username=user)
            elif hasattr(user, 'id') and not isinstance(user, User):
                user = User.objects.get(id=user.id)
            CartItem.objects.filter(user=user).update(selected=True)
            return Response({"message": "已全选购物车商品", "data": {}}, status=status.HTTP_200_OK)
        except Exception as e:
            logger.error(f"全选失败: {str(e)}", exc_info=True)
            return Response({"message": f"全选失败：{str(e)}", "data": {}}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    @action(methods=['post'], detail=False)
    def unselect_all(self, request):
        try:
            user = request.user
            if isinstance(user, str):
                user = User.objects.get(username=user)
            elif hasattr(user, 'id') and not isinstance(user, User):
                user = User.objects.get(id=user.id)
            CartItem.objects.filter(user=user).update(selected=False)
            return Response({"message": "已取消全选", "data": {}}, status=status.HTTP_200_OK)
        except Exception as e:
            logger.error(f"取消全选失败: {str(e)}", exc_info=True)
            return Response({"message": f"取消全选失败：{str(e)}", "data": {}},
                            status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    @action(methods=['post'], detail=True)
    def update_quantity(self, request, pk=None):
        try:
            cart_item = self.get_object()
            quantity = request.data.get('quantity')

            if not quantity:
                return Response({"message": "请传入数量参数", "data": {}}, status=status.HTTP_400_BAD_REQUEST)

            try:
                quantity = int(quantity)
            except ValueError:
                return Response({"message": "数量必须是整数", "data": {}}, status=status.HTTP_400_BAD_REQUEST)

            if quantity <= 0:
                return Response({"message": "数量必须是正整数（大于0）", "data": {}}, status=status.HTTP_400_BAD_REQUEST)

            if quantity > cart_item.product.stock:
                return Response({"message": f"库存不足，当前库存：{cart_item.product.stock}", "data": {}},
                                status=status.HTTP_400_BAD_REQUEST)

            cart_item.quantity = quantity
            cart_item.save()

            serializer = self.get_serializer(cart_item)
            return Response({"message": "数量更新成功", "data": serializer.data}, status=status.HTTP_200_OK)
        except Exception as e:
            logger.error(f"更新数量失败: {str(e)}", exc_info=True)
            return Response({"message": f"更新数量失败：{str(e)}", "data": {}},
                            status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    @action(methods=['post'], detail=True)
    def toggle_select(self, request, pk=None):
        try:
            cart_item = self.get_object()
            cart_item.selected = not cart_item.selected
            cart_item.save()
            serializer = self.get_serializer(cart_item)
            return Response(
                {"message": f"已{'选中' if cart_item.selected else '取消选中'}该商品", "data": serializer.data},
                status=status.HTTP_200_OK)
        except Exception as e:
            logger.error(f"切换选中状态失败: {str(e)}", exc_info=True)
            return Response({"message": f"切换选中状态失败：{str(e)}", "data": {}},
                            status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    @action(methods=['get'], detail=False)
    def selected_items(self, request):
        try:
            user = request.user
            if isinstance(user, str):
                user = User.objects.get(username=user)
            elif hasattr(user, 'id') and not isinstance(user, User):
                user = User.objects.get(id=user.id)
            items = CartItem.objects.filter(user=user, selected=True).select_related('product')
            serializer = self.get_serializer(items, many=True)
            return Response({"message": "获取选中商品成功", "data": serializer.data}, status=status.HTTP_200_OK)
        except Exception as e:
            logger.error(f"获取选中商品失败: {str(e)}", exc_info=True)
            return Response({"message": f"获取选中商品失败：{str(e)}", "data": []},
                            status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    def destroy(self, request, *args, **kwargs):
        try:
            instance = self.get_object()
            self.perform_destroy(instance)
            return Response({"message": "删除购物车商品成功", "data": {}}, status=status.HTTP_204_NO_CONTENT)
        except Exception as e:
            logger.error(f"删除失败: {str(e)}", exc_info=True)
            return Response({"message": f"删除失败：{str(e)}", "data": {}}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)