from django.contrib import admin
from .models import (
    Category, Product, ProductImage, Banner, Message
)

# 1. 注册商品分类模型（匹配你的Category模型字段）
@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    """商品分类后台管理"""
    # 列表显示的字段（完全匹配你的Category模型）
    list_display = ('name', 'parent', 'level', 'sort', 'is_active', 'created_at')
    # 列表筛选条件
    list_filter = ('parent', 'level', 'is_active')
    # 搜索字段
    search_fields = ('name',)
    # 只读字段（自动生成/计算的）
    readonly_fields = ('level', 'created_at', 'updated_at')
    # 编辑页面的字段分组
    fieldsets = (
        ('基础信息', {
            'fields': ('name', 'parent', 'sort', 'is_active')
        }),
        ('系统信息', {
            'fields': ('level', 'created_at', 'updated_at'),
            'classes': ('collapse',)  # 折叠显示
        }),
    )

# 2. 注册商品图片（作为Product的内联表单）
class ProductImageInline(admin.TabularInline):
    """商品图片内联编辑"""
    model = ProductImage
    extra = 1  # 默认显示1个图片上传框
    fields = ('image', 'sort')
    ordering = ('sort',)

# 3. 注册商品模型（匹配你的Product模型字段）
@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    """商品后台管理"""
    # 列表显示的字段（完全匹配你的Product模型）
    list_display = (
        'name', 'category', 'price', 'original_price',
        'stock', 'sales', 'is_hot', 'is_on_sale', 'created_at'
    )
    # 列表筛选条件（匹配你的字段）
    list_filter = ('category', 'is_hot', 'is_on_sale')
    # 搜索字段
    search_fields = ('name', 'description')
    # 只读字段
    readonly_fields = ('sales', 'created_at', 'updated_at')
    # 内联编辑商品图片
    inlines = [ProductImageInline]
    # 编辑页面字段分组
    fieldsets = (
        ('基础信息', {
            'fields': ('name', 'category', 'price', 'original_price', 'stock')
        }),
        ('商品状态', {
            'fields': ('is_hot', 'is_on_sale')
        }),
        ('商品内容', {
            'fields': ('description', 'cover_image')
        }),
        ('系统信息', {
            'fields': ('sales', 'created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

# 4. 注册轮播图模型（匹配你的Banner模型）
@admin.register(Banner)
class BannerAdmin(admin.ModelAdmin):
    """轮播图后台管理"""
    list_display = ('title', 'link', 'sort', 'is_active', 'created_at')
    list_filter = ('is_active',)
    search_fields = ('title', 'link')
    readonly_fields = ('created_at', 'updated_at')

# 5. 注册客服消息模型（修复list_display_links报错）
@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    """客服消息后台管理"""
    # 修复：list_display中添加content字段，匹配list_display_links
    list_display = ('user', 'product', 'message_type', 'content', 'is_read', 'created_at')
    list_filter = ('message_type', 'is_read')
    search_fields = ('content',)
    readonly_fields = ('created_at',)
    # 修复：content在list_display中存在，现在可以正常作为链接
    list_display_links = ('content',)
    # 禁止删除（可选，保留消息记录）
    def has_delete_permission(self, request, obj=None):
        return False