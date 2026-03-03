from rest_framework import viewsets, status, permissions
from rest_framework.response import Response
from rest_framework.decorators import action
from django.db import models  # 核心新增：导入models用于指定DecimalField
from django.db.models import Sum, F
from django.db.models.functions import Coalesce
from decimal import Decimal  # 新增：导入Decimal类型，解决类型混合问题
from .models import CartItem
from .serializers import CartItemSerializer, CartSummarySerializer
from products.models import Product
from users.models import User  # 导入自定义User模型
import logging

logger = logging.getLogger(__name__)


class CartItemViewSet(viewsets.ModelViewSet):
    """购物车项视图集（最终稳定版）"""
    queryset = CartItem.objects.all()
    serializer_class = CartItemSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        """修复：手动获取正确的User实例（兼容所有认证场景）"""
        user = self.request.user
        # 场景1：user是用户名字符串（如test01）
        if isinstance(user, str):
            user = User.objects.get(username=user)
        # 场景2：user是内置User对象，不是自定义User
        elif hasattr(user, 'id') and not isinstance(user, User):
            user = User.objects.get(id=user.id)
        # 场景3：user是匿名用户（理论上不会走到这，因为有IsAuthenticated权限）
        elif not user.is_authenticated:
            return CartItem.objects.none()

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
        """获取购物车汇总（彻底修复所有类型混合问题）"""
        try:
            # 修复用户实例
            user = request.user
            if isinstance(user, str):
                user = User.objects.get(username=user)
            elif hasattr(user, 'id') and not isinstance(user, User):
                user = User.objects.get(id=user.id)

            cart_items = CartItem.objects.filter(user=user).select_related('product')

            # 计算总数量
            total_items = cart_items.aggregate(
                count=Coalesce(Sum('quantity'), 0)
            )['count']

            # 核心修复1：Sum指定output_field，Coalesce默认值用Decimal('0.00')
            total_price = cart_items.aggregate(
                sum=Coalesce(
                    Sum(
                        F('quantity') * F('product__price'),
                        output_field=models.DecimalField(max_digits=10, decimal_places=2)
                    ),
                    Decimal('0.00')  # 关键：用Decimal类型而非float
                )
            )['sum']

            # 计算选中商品数量
            selected_items = cart_items.filter(selected=True).aggregate(
                count=Coalesce(Sum('quantity'), 0)
            )['count']

            # 核心修复2：选中金额同样用Decimal默认值
            selected_price = cart_items.filter(selected=True).aggregate(
                sum=Coalesce(
                    Sum(
                        F('quantity') * F('product__price'),
                        output_field=models.DecimalField(max_digits=10, decimal_places=2)
                    ),
                    Decimal('0.00')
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
            return Response({
                "message": "获取购物车汇总成功",
                "data": serializer.data
            }, status=status.HTTP_200_OK)
        except Exception as e:
            logger.error(f"获取购物车汇总失败: {str(e)}", exc_info=True)
            # 兜底默认值也用Decimal，避免类型问题
            return Response({
                "message": f"获取购物车汇总失败：{str(e)}",
                "data": {
                    "total_items": 0,
                    "total_price": Decimal('0.00'),
                    "selected_items": 0,
                    "selected_price": Decimal('0.00')
                }
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    @action(methods=['post'], detail=False)
    def select_all(self, request):
        """全选购物车"""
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
        """取消全选"""
        try:
            user = request.user
            if isinstance(user, str):
                user = User.objects.get(username=user)
            elif hasattr(user, 'id') and not isinstance(user, User):
                user = User.objects.get(id=user.id)
            CartItem.objects.filter(user=user).update(selected=False)
            return Response({"message": "已取消全选", "data": {}}, status=status.HTTP_200_OK)  # 修复：这里之前错写为500
        except Exception as e:
            logger.error(f"取消全选失败: {str(e)}", exc_info=True)
            return Response({"message": f"取消全选失败：{str(e)}", "data": {}},
                            status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    @action(methods=['post'], detail=True)
    def update_quantity(self, request, pk=None):
        """更新商品数量"""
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
        """切换选中状态"""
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
        """获取选中的购物车项"""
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
        """删除购物车项"""
        try:
            instance = self.get_object()
            self.perform_destroy(instance)
            return Response({"message": "删除购物车商品成功", "data": {}}, status=status.HTTP_204_NO_CONTENT)
        except Exception as e:
            logger.error(f"删除失败: {str(e)}", exc_info=True)
            return Response({"message": f"删除失败：{str(e)}", "data": {}}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)