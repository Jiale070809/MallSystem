from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
# 注册用户视图集（无需指定 basename，GenericViewSet 会自动处理）
router.register(r'users', views.UserViewSet)
# 注册地址视图集
router.register(r'addresses', views.AddressViewSet)

urlpatterns = [
    path('', include(router.urls)),
    # 以下 action 会自动生成 URL：
    # /api/users/register/  - 注册
    # /api/users/login/     - 登录
    # /api/users/profile/   - 获取个人信息
    # /api/users/update_profile/ - 更新个人信息
    # /api/addresses/<pk>/set_default/ - 设置默认地址
    # /api/addresses/default_address/ - 获取默认地址
]