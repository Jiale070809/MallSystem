from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
# 注册购物车项视图集
router.register(r'cart-items', views.CartItemViewSet, basename='cart-item')

urlpatterns = [
    path('', include(router.urls)),
    # 以下 action 会自动生成 URL：
    # /api/cart-items/summary/          - 获取购物车汇总
    # /api/cart-items/select_all/       - 全选
    # /api/cart-items/unselect_all/     - 取消全选
    # /api/cart-items/<pk>/update_quantity/ - 更新数量
    # /api/cart-items/<pk>/toggle_select/   - 切换选中状态
    # /api/cart-items/selected_items/   - 获取选中项
]