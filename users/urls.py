from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views

router = DefaultRouter()
# 注册用户视图集（无需指定 basename，GenericViewSet 会自动处理）
# 生成的基础URL：/api/users/
router.register(r'users', views.UserViewSet)
# 注册地址视图集
# 生成的基础URL：/api/addresses/
router.register(r'addresses', views.AddressViewSet)

urlpatterns = [
    path('', include(router.urls)),
    # ========== 关键补充：明确ViewSet action对应的实际URL ==========
    # 验证码相关
    # POST /api/users/send_sms_code/  - 发送验证码（对应UserViewSet的send_sms_code action）
    # 注册/登录相关
    # POST /api/users/register_by_phone/  - 手机号注册（对应register_by_phone action）
    # POST /api/users/login_by_sms/       - 短信登录（对应login_by_sms action）
    # POST /api/users/login/              - 密码登录（对应login action）
    # 用户信息相关
    # GET  /api/users/profile/            - 获取个人信息（对应profile action）
    # PUT  /api/users/update_profile/     - 更新个人信息（对应update_profile action）
    # 地址相关
    # POST /api/addresses/<pk>/set_default/ - 设置默认地址（对应set_default action）
    # GET  /api/addresses/default_address/ - 获取默认地址（对应default_address action）
]