from rest_framework import viewsets, status, permissions, filters
from rest_framework.response import Response
from rest_framework.decorators import action
from django_filters.rest_framework import DjangoFilterBackend
from .models import Category, Product, ProductImage, Banner, Message
from .serializers import (
    CategorySerializer, ProductListSerializer, ProductDetailSerializer,
    ProductImageSerializer, BannerSerializer, MessageSerializer
)


class CategoryViewSet(viewsets.ModelViewSet):
    """分类视图集"""
    queryset = Category.objects.filter(is_active=True)
    serializer_class = CategorySerializer
    permission_classes = [permissions.AllowAny]
    filter_backends = [filters.OrderingFilter]
    ordering_fields = ['sort', 'created_at']

    @action(methods=['get'], detail=False)
    def tree(self, request):
        """获取分类树形结构"""
        categories = self.get_queryset().filter(parent=None)
        serializer = self.get_serializer(categories, many=True)
        return Response(serializer.data)


class ProductViewSet(viewsets.ModelViewSet):
    """商品视图集"""
    queryset = Product.objects.all()
    permission_classes = [permissions.AllowAny]
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['category', 'is_hot', 'is_on_sale']
    search_fields = ['name', 'description']
    ordering_fields = ['price', 'sales', 'created_at']

    def get_serializer_class(self):
        """根据不同动作返回不同序列化器"""
        if self.action == 'list':
            return ProductListSerializer
        return ProductDetailSerializer

    @action(methods=['get'], detail=False)
    def hot_products(self, request):
        """获取热门推荐商品"""
        products = self.get_queryset().filter(is_hot=True, is_on_sale=True)
        serializer = self.get_serializer(products, many=True)
        return Response(serializer.data)

    @action(methods=['get'], detail=False)
    def search(self, request):
        """商品搜索"""
        keyword = request.query_params.get('keyword', '')
        category_id = request.query_params.get('category_id', '')

        queryset = self.get_queryset().filter(is_on_sale=True)

        if keyword:
            queryset = queryset.filter(name__icontains=keyword)
        if category_id:
            queryset = queryset.filter(category_id=category_id)

        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)

        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)


class ProductImageViewSet(viewsets.ModelViewSet):
    """商品图片视图集"""
    queryset = ProductImage.objects.all()
    serializer_class = ProductImageSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]


class BannerViewSet(viewsets.ModelViewSet):
    """轮播图视图集"""
    queryset = Banner.objects.filter(is_active=True)
    serializer_class = BannerSerializer
    permission_classes = [permissions.AllowAny]

    @action(methods=['get'], detail=False)
    def active_banners(self, request):
        """获取启用的轮播图"""
        banners = self.get_queryset()
        serializer = self.get_serializer(banners, many=True)
        return Response(serializer.data)


class MessageViewSet(viewsets.ModelViewSet):
    """客服消息视图集"""
    queryset = Message.objects.all()
    serializer_class = MessageSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        """普通用户只能看到自己的消息，管理员可以看到所有"""
        user = self.request.user
        if user.is_staff:
            return self.queryset
        return self.queryset.filter(user=user)

    @action(methods=['post'], detail=True)
    def mark_read(self, request, pk=None):
        """标记消息为已读"""
        message = self.get_object()
        # 只有管理员或消息发送者可以标记
        if request.user.is_staff or message.user == request.user:
            message.is_read = True
            message.save()
            return Response({"message": "消息已标记为已读"})
        return Response(
            {"message": "无权限操作"},
            status=status.HTTP_403_FORBIDDEN
        )

    @action(methods=['post'], detail=True)
    def reply(self, request, pk=None):
        """客服回复消息"""
        message = self.get_object()
        if not request.user.is_staff:
            return Response(
                {"message": "只有管理员可以回复消息"},
                status=status.HTTP_403_FORBIDDEN
            )

        content = request.data.get('content')
        if not content:
            return Response(
                {"message": "回复内容不能为空"},
                status=status.HTTP_400_BAD_REQUEST
            )

        reply = Message.objects.create(
            user=message.user,
            product=message.product,
            content=content,
            message_type='admin',
            is_read=False
        )

        # 标记原消息为已读
        message.is_read = True
        message.save()

        serializer = self.get_serializer(reply)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
