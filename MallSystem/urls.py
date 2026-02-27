# MallSystem/urls.py（项目根 URL 配置）
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from django.views.generic import RedirectView

# JWT 相关导入（如需启用 Token 登录需保留）
from rest_framework_simplejwt.views import (
    TokenObtainPairView,
    TokenRefreshView,
)

# 核心 URL 配置
urlpatterns = [
    # 后台管理系统
    path('admin/', admin.site.urls),

    # ========== 各应用 API 路由 ==========
    # 用户模块（注册/登录/地址）
    path('api/', include('users.urls')),
    # 商品模块（分类/商品/轮播图/消息）
    path('api/', include('products.urls')),
    # 购物车模块
    path('api/', include('carts.urls')),
    # 订单模块
    path('api/', include('orders.urls')),

    # ========== JWT 令牌接口 ==========
    # 获取 Token（登录）
    path('api/token/', TokenObtainPairView.as_view(), name='token_obtain_pair'),
    # 刷新 Token
    path('api/token/refresh/', TokenRefreshView.as_view(), name='token_refresh'),

    # ========== 根路径重定向 ==========
    # 访问 http://localhost:8000/ 自动跳转到后台管理
    path('', RedirectView.as_view(url='/admin/', permanent=True)),
]

# 开发环境下提供媒体文件访问（如上传的图片）
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)