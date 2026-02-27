from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'categories', views.CategoryViewSet)
router.register(r'products', views.ProductViewSet)
router.register(r'product-images', views.ProductImageViewSet)
router.register(r'banners', views.BannerViewSet)
router.register(r'messages', views.MessageViewSet)

urlpatterns = [
    path('', include(router.urls)),
    # 自动生成的 action URL：
    # /api/categories/tree/          - 分类树形结构
    # /api/products/search/          - 商品搜索
    # /api/products/hot_products/    - 热门商品
    # /api/banners/active_banners/   - 启用的轮播图
    # /api/messages/<pk>/mark_read/  - 标记已读
    # /api/messages/unread/          - 未读消息
]