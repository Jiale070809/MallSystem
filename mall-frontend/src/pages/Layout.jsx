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
  // 1. 改回原来的变量名 userInfo
  const [userInfo, setUserInfo] = useState(null);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    const localUser = getUserInfo();
    if (localUser) {
      // 2. 这里用 setUserInfo
      setUserInfo(localUser);
      return;
    }

    if (isLogin()) {
      setLoading(true);
      userApi.profile()
        .then(res => {
          // 3. 这里用 setUserInfo
          setUserInfo(res);
          setUserInfo(res);
          setLoading(false);
        })
        .catch(error => {
          console.error('获取用户信息失败：', error);
          setLoading(false);
          if (error.response?.status === 401) {
            removeToken();
            // 4. 这里用 setUserInfo
            setUserInfo(null);
          }
        });
    } else {
      // 5. 这里用 setUserInfo
      setUserInfo(null);
    }
  }, [navigate, location.pathname]);

  const handleLogout = () => {
    removeToken();
    // 6. 这里用 setUserInfo
    setUserInfo(null);
    message.success('退出登录成功');
    navigate('/login', { replace: true });
  };

  const handleCartClick = () => {
    // 7. 这里改回 userInfo
    const isReallyLogin = isLogin() && userInfo;

    if (isReallyLogin) {
      navigate('/cart');
    } else {
      message.warning('请先登录后再访问购物车');
      navigate('/login', { state: { from: '/cart' } });
    }
  };

  const userMenu = [
    { key: 'profile', label: <Link to="/profile">个人中心</Link>, icon: <UserOutlined /> },
    { key: 'orders', label: <Link to="/orders">我的订单</Link>, icon: <OrderedListOutlined /> },
    { key: 'logout', label: <span onClick={handleLogout}>退出登录</span>, icon: <LogoutOutlined /> }
  ];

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
          ) : isLogin() && userInfo ? ( // 8. 这里改回 userInfo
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
