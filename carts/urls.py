from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'cart-items', views.CartItemViewSet, basename='cart-item')  # 购物车项

urlpatterns = [
    path('', include(router.urls)),
    # 可选：添加购物车结算接口
    # path('checkout/', views.cart_checkout, name='cart_checkout'),
]