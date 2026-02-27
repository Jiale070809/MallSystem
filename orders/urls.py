from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
router.register(r'orders', views.OrderViewSet, basename='order')          # 订单管理
router.register(r'order-items', views.OrderItemViewSet, basename='order-item')  # 订单项

urlpatterns = [
    path('', include(router.urls)),
    # 可选：添加订单状态更新接口
    # path('orders/<int:pk>/status/', views.update_order_status, name='update_order_status'),
]