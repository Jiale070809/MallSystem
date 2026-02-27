from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

# 创建路由器并注册视图集
router = DefaultRouter()
router.register(r'users', views.UserViewSet, basename='user')  # 用户管理
router.register(r'addresses', views.AddressViewSet, basename='address')  # 收货地址

# 定义 URL 模式
urlpatterns = [
    # 包含路由器生成的所有 URL
    path('', include(router.urls)),
    # 可选：添加自定义用户登录/注销 URL（如果需要）
    # path('login/', views.user_login, name='user_login'),
    # path('logout/', views.user_logout, name='user_logout'),
]