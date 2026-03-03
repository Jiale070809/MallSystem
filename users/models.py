from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils.translation import gettext_lazy as _

# 自定义用户模型，解决反向关联冲突
class User(AbstractUser):
    """自定义用户模型（替代内置 auth.User）"""
    phone = models.CharField(max_length=11, unique=True, verbose_name=_("手机号"))
    avatar = models.CharField(  # 已替换为 CharField，无 Pillow 依赖
        max_length=200,
        null=True,
        blank=True,
        default='',  # 新增默认值，避免空值报错
        verbose_name=_("头像")
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_("创建时间"))
    updated_at = models.DateTimeField(auto_now=True, verbose_name=_("更新时间"))

    # 核心修复：为冲突字段指定唯一的 related_name
    class Meta:
        verbose_name = _("用户")
        verbose_name_plural = _("用户")
        ordering = ['-id']

    # 覆盖 groups 和 user_permissions 字段，指定唯一 related_name
    groups = models.ManyToManyField(
        'auth.Group',
        verbose_name=_('groups'),
        blank=True,
        related_name='mall_user_groups',  # 唯一名称，避免冲突
        related_query_name='mall_user',
    )
    user_permissions = models.ManyToManyField(
        'auth.Permission',
        verbose_name=_('user permissions'),
        blank=True,
        related_name='mall_user_permissions',  # 唯一名称，避免冲突
        related_query_name='mall_user',
    )

    def __str__(self):
        return self.username or self.phone

class Address(models.Model):
    """收货地址模型（无需修改）"""
    user = models.ForeignKey(
        # 用 settings.AUTH_USER_MODEL 替代直接引用，更规范
        'users.User',
        on_delete=models.CASCADE,
        related_name='addresses',
        verbose_name=_("所属用户")
    )
    receiver = models.CharField(max_length=50, verbose_name=_("收件人"))
    phone = models.CharField(max_length=11, verbose_name=_("收件人电话"))
    province = models.CharField(max_length=20, verbose_name=_("省份"))
    city = models.CharField(max_length=20, verbose_name=_("城市"))
    district = models.CharField(max_length=20, verbose_name=_("区县"))
    detail_address = models.CharField(max_length=200, verbose_name=_("详细地址"))
    zip_code = models.CharField(
        max_length=6,
        null=True,
        blank=True,
        default='',  # 新增默认值
        verbose_name=_("邮政编码")
    )
    is_default = models.BooleanField(default=False, verbose_name=_("是否默认"))
    created_at = models.DateTimeField(auto_now_add=True, verbose_name=_("创建时间"))
    updated_at = models.DateTimeField(auto_now=True, verbose_name=_("更新时间"))

    class Meta:
        verbose_name = _("收货地址")
        verbose_name_plural = _("收货地址")
        ordering = ['-is_default', '-updated_at']

    def __str__(self):
        return f"{self.receiver} - {self.province}{self.city}{self.district}{self.detail_address}"

    def save(self, *args, **kwargs):
        if self.is_default:
            Address.objects.filter(user=self.user, is_default=True).update(is_default=False)
        super().save(*args, **kwargs)