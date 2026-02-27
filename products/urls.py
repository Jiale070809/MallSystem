from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'categories', views.CategoryViewSet, basename='category')  # 商品分类
router.register(r'products', views.ProductViewSet, basename='product')      # 商品管理
router.register(r'product-images', views.ProductImageViewSet, basename='product-image')  # 商品图片
router.register(r'banners', views.BannerViewSet, basename='banner')        # 轮播图
router.register(r'messages', views.MessageViewSet, basename='message')     # 客服消息

urlpatterns = [
    path('', include(router.urls)),
    # 可选：添加商品搜索接口
    # path('products/search/', views.product_search, name='product_search'),
]