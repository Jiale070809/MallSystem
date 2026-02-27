import uuid
from django.db import models
from users.models import User, Address
from products.models import Product


class Order(models.Model):
    """订单主表"""
    ORDER_STATUS_CHOICES = (
        ('pending_payment', '待支付'),
        ('pending_delivery', '待发货'),
        ('pending_receipt', '待收货'),
        ('completed', '已完成'),
        ('cancelled', '已取消'),
    )

    order_number = models.CharField(
        max_length=30,
        unique=True,
        verbose_name="订单编号"
    )
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='orders',
        verbose_name="所属用户"
    )
    address = models.ForeignKey(
        Address,
        on_delete=models.SET_NULL,
        null=True,
        verbose_name="收货地址"
    )
    total_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name="订单总金额"
    )
    status = models.CharField(
        max_length=20,
        choices=ORDER_STATUS_CHOICES,
        default='pending_payment',
        verbose_name="订单状态"
    )
    remark = models.CharField(
        max_length=500,
        null=True,
        blank=True,
        verbose_name="订单备注"
    )
    payment_time = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name="支付时间"
    )
    delivery_time = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name="发货时间"
    )
    receipt_time = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name="收货时间"
    )
    cancel_time = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name="取消时间"
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="创建时间")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="更新时间")

    class Meta:
        verbose_name = "订单"
        verbose_name_plural = "订单"
        ordering = ['-created_at']

    def __str__(self):
        return self.order_number

    def save(self, *args, **kwargs):
        """自动生成订单编号"""
        if not self.order_number:
            # 生成唯一订单号：时间戳 + 随机字符串
            self.order_number = f"ORD{uuid.uuid4().hex[:16].upper()}"
        super().save(*args, **kwargs)


class OrderItem(models.Model):
    """订单项"""
    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name='items',
        verbose_name="所属订单"
    )
    product = models.ForeignKey(
        Product,
        on_delete=models.SET_NULL,
        null=True,
        verbose_name="商品"
    )
    product_name = models.CharField(max_length=200, verbose_name="商品名称")
    product_image = models.CharField(max_length=200, null=True, blank=True, verbose_name="商品图片")
    product_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name="商品单价"
    )
    quantity = models.IntegerField(default=1, verbose_name="数量")
    amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name="小计金额"
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="创建时间")

    class Meta:
        verbose_name = "订单项"
        verbose_name_plural = "订单项"

    def __str__(self):
        return f"{self.order.order_number} - {self.product_name} x {self.quantity}"