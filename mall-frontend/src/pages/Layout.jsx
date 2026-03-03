import { Layout, Menu, Button, Avatar, Dropdown, message } from 'antd';
import { Link, Outlet, useNavigate, useLocation } from 'react-router-dom';
import {
  HomeOutlined, ShoppingOutlined, ShoppingCartOutlined,
  UserOutlined, OrderedListOutlined, LoginOutlined,
  UserAddOutlined, LogoutOutlined
} from '@ant-design/icons';
import { isLogin, removeToken, getUserInfo, setUserInfo } from '../utils/auth';
import { userApi } from '../api';
import { useState, useEffect } from 'react';

const { Header, Content, Footer } = Layout;

const LayoutPage = () => {
  const navigate = useNavigate();
  const location = useLocation();
  const [userInfo, setUserInfo] = useState(null);
  const [loading, setLoading] = useState(false);

  // 调用正确的方法名 + 完善日志
  useEffect(() => {
    console.log('🔍 isLogin() 返回：', isLogin());
    // 1. 优先读取本地用户信息
    const localUser = getUserInfo();
    if (localUser) {
      setUserInfo(localUser);
      console.log('✅ 从本地读取用户信息：', localUser);
      return;
    }

    // 2. 已登录但本地无信息，调用接口获取
    if (isLogin()) {
      setLoading(true);
      console.log('🔍 开始调用 getProfile 接口');
      // 优先用 getProfile（原有方法名）
      userApi.getProfile()
        .then(res => {
          console.log('✅ 接口返回用户信息：', res);
          setUserInfo(res);
          setUserInfo(res); // 同步到本地存储
          setLoading(false);
        })
        .catch(error => {
          console.error('❌ 获取用户信息失败：', error);
          setLoading(false);
          // 仅 Token 过期时清除
          if (error.response?.status === 401) {
            removeToken();
            setUserInfo(null);
            navigate('/login');
          }
        });
    } else {
      setUserInfo(null);
      console.log('🔴 未登录，清空用户信息');
    }
  }, [navigate, location.pathname]);

  // 退出登录
  const handleLogout = () => {
    removeToken();
    setUserInfo(null);
    message.success('退出登录成功');
    navigate('/login', { replace: true });
  };

  // 购物车点击逻辑（精准判断）
  const handleCartClick = () => {
    const isReallyLogin = isLogin() && userInfo;
    console.log('🛒 点击购物车，登录状态：', isReallyLogin);

    if (isReallyLogin) {
      navigate('/cart'); // 已登录直接跳转
    } else {
      message.warning('请先登录后再访问购物车');
      navigate('/login', { state: { from: '/cart' } }); // 未登录跳登录
    }
  };

  // 用户菜单
  const userMenu = [
    { key: 'profile', label: <Link to="/profile">个人中心</Link>, icon: <UserOutlined /> },
    { key: 'orders', label: <Link to="/orders">我的订单</Link>, icon: <OrderedListOutlined /> },
    { key: 'logout', label: <span onClick={handleLogout}>退出登录</span>, icon: <LogoutOutlined /> }
  ];

  // 导航菜单
  const navItems = [
    { key: 'home', label: <Link to="/">首页</Link>, icon: <HomeOutlined /> },
    { key: 'products', label: <Link to="/products">商品列表</Link>, icon: <ShoppingOutlined /> },
    {
      key: 'cart',
      label: (
        <Button
          type="text"
          icon={<ShoppingCartOutlined />}
          onClick={handleCartClick}
          style={{ color: 'white', padding: 0 }}
        >
          购物车
        </Button>
      ),
      icon: <ShoppingCartOutlined />
    }
  ];

  return (
    <Layout style={{ minHeight: '100vh' }}>
      <Header style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <div style={{ color: 'white', fontSize: '20px', fontWeight: 'bold' }}>商城系统</div>

        <Menu
          mode="horizontal"
          items={navItems}
          theme="dark"
          selectedKeys={[
            location.pathname === '/' ? 'home' :
            location.pathname.startsWith('/products') ? 'products' :
            location.pathname.startsWith('/cart') ? 'cart' : ''
          ]}
        />

        <div>
          {loading ? (
            <Avatar icon={<UserOutlined />} style={{ color: 'white' }} />
          ) : isLogin() && userInfo ? (
            <Dropdown menu={{ items: userMenu }} trigger={['click']} placement="bottomRight">
              <div style={{ display: 'flex', alignItems: 'center', cursor: 'pointer', color: 'white' }}>
                <Avatar icon={<UserOutlined />} src={userInfo?.avatar} />
                <span style={{ marginLeft: 8 }}>{userInfo?.username}</span>
              </div>
            </Dropdown>
          ) : (
            <div style={{ display: 'flex', gap: 8 }}>
              <Button
                type="text"
                icon={<LoginOutlined />}
                onClick={() => navigate('/login')}
                style={{ color: 'white' }}
              >
                登录
              </Button>
              <Button
                type="text"
                icon={<UserAddOutlined />}
                onClick={() => navigate('/register')}
                style={{ color: 'white' }}
              >
                注册
              </Button>
            </div>
          )}
        </div>
      </Header>

      <Content style={{ padding: '0 50px', marginTop: 20 }}>
        <div style={{ background: '#fff', padding: 24, minHeight: 600 }}>
          <Outlet />
        </div>
      </Content>

      <Footer style={{ textAlign: 'center' }}>
        商城系统 ©{new Date().getFullYear()}
      </Footer>
    </Layout>
  );
};

export default LayoutPage;