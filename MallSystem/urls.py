from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

# 导入各模块视图
from users.views import UserViewSet, AddressViewSet
from products.views import (
    CategoryViewSet, ProductViewSet, BannerViewSet,
    MessageViewSet, ProductImageViewSet
)
from carts.views import CartItemViewSet
from orders.views import OrderViewSet, OrderItemViewSet

# 创建路由器
router = DefaultRouter()

# 注册用户模块路由
router.register(r'users', UserViewSet, basename='user')
router.register(r'addresses', AddressViewSet, basename='address')

# 注册商品模块路由
router.register(r'categories', CategoryViewSet, basename='category')
router.register(r'products', ProductViewSet, basename='product')
router.register(r'product-images', ProductImageViewSet, basename='product-image')
router.register(r'banners', BannerViewSet, basename='banner')
router.register(r'messages', MessageViewSet, basename='message')

# 注册购物车路由
router.register(r'cart-items', CartItemViewSet, basename='cart-item')

# 注册订单路由
router.register(r'orders', OrderViewSet, basename='order')
router.register(r'order-items', OrderItemViewSet, basename='order-item')

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include(router.urls)),
    path('api/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),
]

# 媒体文件访问路由
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
