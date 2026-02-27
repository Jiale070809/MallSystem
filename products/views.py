from rest_framework import viewsets, status, permissions
from rest_framework.response import Response
from rest_framework.decorators import action
from django.db.models import Q
from .models import Category, Product, ProductImage, Banner, Message
from .serializers import (
    CategorySerializer, ProductSerializer, ProductImageSerializer,
    BannerSerializer, MessageSerializer
)


# 分类视图集
class CategoryViewSet(viewsets.ModelViewSet):
    """商品分类视图集"""
    queryset = Category.objects.all()
    serializer_class = CategorySerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        """支持按层级/状态筛选"""
        queryset = Category.objects.all()
        level = self.request.query_params.get('level')
        is_active = self.request.query_params.get('is_active')

        if level:
            queryset = queryset.filter(level=level)
        if is_active is not None:
            queryset = queryset.filter(is_active=is_active == 'true')
        return queryset

    @action(methods=['get'], detail=False)
    def tree(self, request):
        """获取分类树形结构"""
        categories = self.get_queryset().filter(parent=None)
        serializer = self.get_serializer(categories, many=True)
        return Response(serializer.data)


# 商品视图集
class ProductViewSet(viewsets.ModelViewSet):
    """商品视图集"""
    queryset = Product.objects.all()
    serializer_class = ProductSerializer
    permission_classes = [permissions.AllowAny]

    def get_queryset(self):
        """支持分类/热度/上架状态筛选"""
        queryset = Product.objects.all()
        category_id = self.request.query_params.get('category')
        is_hot = self.request.query_params.get('is_hot')
        is_on_sale = self.request.query_params.get('is_on_sale')

        if category_id:
            queryset = queryset.filter(category_id=category_id)
        if is_hot is not None:
            queryset = queryset.filter(is_hot=is_hot == 'true')
        if is_on_sale is not None:
            queryset = queryset.filter(is_on_sale=is_on_sale == 'true')
        return queryset

    @action(methods=['get'], detail=False)
    def search(self, request):
        """商品搜索接口"""
        keyword = request.query_params.get('keyword', '')
        if not keyword:
            return Response(
                {"message": "请输入搜索关键词"},
                status=status.HTTP_400_BAD_REQUEST
            )

        products = self.get_queryset().filter(
            Q(name__icontains=keyword) | Q(description__icontains=keyword)
        )
        serializer = self.get_serializer(products, many=True)
        return Response(serializer.data)

    @action(methods=['get'], detail=False)
    def hot_products(self, request):
        """获取热门商品"""
        products = self.get_queryset().filter(is_hot=True, is_on_sale=True)[:10]
        serializer = self.get_serializer(products, many=True)
        return Response(serializer.data)


# 商品图片视图集
class ProductImageViewSet(viewsets.ModelViewSet):
    """商品图片视图集"""
    serializer_class = ProductImageSerializer
    permission_classes = [permissions.IsAdminUser]
    queryset = ProductImage.objects.all()


# 轮播图视图集
class BannerViewSet(viewsets.ModelViewSet):
    """轮播图视图集"""
    queryset = Banner.objects.all()
    serializer_class = BannerSerializer
    permission_classes = [permissions.AllowAny]


    @action(methods=['get'], detail=False)
    def active_banners(self, request):
        """获取启用的轮播图（按排序）"""
        banners = self.get_queryset().order_by('sort')
        serializer = self.get_serializer(banners, many=True)
        return Response(serializer.data)


# 客服消息视图集
class MessageViewSet(viewsets.ModelViewSet):
    """客服消息视图集"""
    queryset = Message.objects.all()
    serializer_class = MessageSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        """普通用户仅看自己的消息，管理员看所有"""
        queryset = Message.objects.all()
        if not self.request.user.is_staff:
            queryset = queryset.filter(user=self.request.user)
        return queryset

    def perform_create(self, serializer):
        """创建消息时自动关联当前用户"""
        serializer.save(user=self.request.user)

    @action(methods=['post'], detail=True)
    def mark_read(self, request, pk=None):
        """标记消息为已读"""
        message = self.get_object()
        message.is_read = True
        message.save()
        return Response({"message": "消息已标记为已读"})

    @action(methods=['get'], detail=False)
    def unread(self, request):
        """获取未读消息"""
        messages = self.get_queryset().filter(is_read=False)
        serializer = self.get_serializer(messages, many=True)
        return Response(serializer.data)