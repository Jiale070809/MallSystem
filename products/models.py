from django.db import models
from users.models import User


class Category(models.Model):
    """商品分类模型"""
    name = models.CharField(max_length=50, verbose_name="分类名称")
    parent = models.ForeignKey(
        'self',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='children',
        verbose_name="父分类"
    )
    level = models.IntegerField(default=1, verbose_name="分类级别")
    is_active = models.BooleanField(default=True, verbose_name="是否启用")
    sort = models.IntegerField(default=0, verbose_name="排序")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="创建时间")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="更新时间")

    class Meta:
        verbose_name = "商品分类"
        verbose_name_plural = "商品分类"
        ordering = ['sort', '-id']

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        """自动计算分类级别"""
        if self.parent:
            self.level = self.parent.level + 1
        else:
            self.level = 1
        super().save(*args, **kwargs)


class Product(models.Model):
    """商品模型"""
    name = models.CharField(max_length=200, verbose_name="商品名称")
    category = models.ForeignKey(
        Category,
        on_delete=models.SET_NULL,
        null=True,
        related_name='products',
        verbose_name="所属分类"
    )
    price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        verbose_name="商品价格"
    )
    original_price = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        null=True,
        blank=True,
        verbose_name="原价"
    )
    stock = models.IntegerField(default=0, verbose_name="库存")
    sales = models.IntegerField(default=0, verbose_name="销量")
    description = models.TextField(null=True, blank=True, verbose_name="商品描述")
    cover_image = models.ImageField(
        upload_to='products/covers/',
        verbose_name="封面图片"
    )
    is_hot = models.BooleanField(default=False, verbose_name="是否热门推荐")
    is_on_sale = models.BooleanField(default=True, verbose_name="是否上架")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="创建时间")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="更新时间")

    class Meta:
        verbose_name = "商品"
        verbose_name_plural = "商品"
        ordering = ['-is_hot', '-created_at']

    def __str__(self):
        return self.name


class ProductImage(models.Model):
    """商品图片模型"""
    product = models.ForeignKey(
        Product,
        on_delete=models.CASCADE,
        related_name='images',
        verbose_name="所属商品"
    )
    image = models.ImageField(
        upload_to='products/images/',
        verbose_name="图片"
    )
    sort = models.IntegerField(default=0, verbose_name="排序")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="创建时间")

    class Meta:
        verbose_name = "商品图片"
        verbose_name_plural = "商品图片"
        ordering = ['sort']

    def __str__(self):
        return f"{self.product.name} - 图片{self.id}"


class Banner(models.Model):
    """轮播图模型"""
    title = models.CharField(max_length=100, verbose_name="标题")
    image = models.ImageField(upload_to='banners/', verbose_name="图片")
    link = models.CharField(max_length=200, verbose_name="跳转链接")
    sort = models.IntegerField(default=0, verbose_name="排序")
    is_active = models.BooleanField(default=True, verbose_name="是否启用")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="创建时间")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="更新时间")

    class Meta:
        verbose_name = "轮播图"
        verbose_name_plural = "轮播图"
        ordering = ['sort']

    def __str__(self):
        return self.title


class Message(models.Model):
    """客服消息模型"""
    MESSAGE_TYPE_CHOICES = (
        ('user', '用户消息'),
        ('admin', '客服回复'),
    )

    user = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        related_name='messages',
        verbose_name="发送用户"
    )
    product = models.ForeignKey(
        Product,
        on_delete=models.SET_NULL,
        null=True,
        related_name='messages',
        verbose_name="关联商品"
    )
    content = models.TextField(verbose_name="消息内容")
    message_type = models.CharField(
        max_length=10,
        choices=MESSAGE_TYPE_CHOICES,
        default='user',
        verbose_name="消息类型"
    )
    is_read = models.BooleanField(default=False, verbose_name="是否已读")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="发送时间")

    class Meta:
        verbose_name = "客服消息"
        verbose_name_plural = "客服消息"
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.get_message_type_display()} - {self.content[:20]}"