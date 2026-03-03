from django.db import models
from users.models import User
from products.models import Product


class CartItem(models.Model):
    """购物车项模型"""
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='cart_items',
        verbose_name="所属用户"
    )
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        verbose_name="商品"
    )
    quantity = models.IntegerField(default=1, verbose_name="数量")
    selected = models.BooleanField(default=True, verbose_name="是否选中")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="创建时间")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="更新时间")

    class Meta:
        verbose_name = "购物车项"
        verbose_name_plural = "购物车项"
        unique_together = ('user', 'product')  # 一个用户一个商品只能有一个购物车项
        ordering = ['-updated_at']

    def __str__(self):
        return f"{self.user.username} - {self.product.name} x {self.quantity}"

    @property
    def total_price(self):
        """计算小计金额（兼容序列化器）"""
        return self.product.price * self.quantity

    # 兼容前端可能的字段名（可选，避免前端改代码）
    @property
    def subtotal(self):
        return self.total_price