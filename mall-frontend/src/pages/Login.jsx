import { Layout, Menu, Button, Avatar, Dropdown } from 'antd';
import { Link, Outlet, useNavigate } from 'react-router-dom';
import {
  HomeOutlined, ShoppingOutlined, ShoppingCartOutlined,
  UserOutlined, OrderedListOutlined, LoginOutlined,
  UserAddOutlined, LogoutOutlined
} from '@ant-design/icons';
import { isLogin, removeToken } from '../utils/auth';
import { userApi } from '../api';
import { useState, useEffect } from 'react';

const { Header, Content, Footer } = Layout;

const LayoutPage = () => {
  const navigate = useNavigate();
  const [userInfo, setUserInfo] = useState(null);

  // 获取用户信息
  useEffect(() => {
    if (isLogin()) {
      userApi.getProfile().then(res => setUserInfo(res));
    }
  }, []);

  // 退出登录
  const handleLogout = () => {
    removeToken();
    setUserInfo(null);
    navigate('/login');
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
    { key: 'cart', label: <Link to="/cart">购物车</Link>, icon: <ShoppingCartOutlined /> }
  ];

  return (
    <Layout style={{ minHeight: '100vh' }}>
      <Header style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <div style={{ color: 'white', fontSize: '20px', fontWeight: 'bold' }}>
          商城系统
        </div>

        <Menu mode="horizontal" items={navItems} theme="dark" />

        <div>
          {isLogin() ? (
            <Dropdown
              menu={{ items: userMenu }}
              trigger={['click']}
              placement="bottomRight"
            >
              <div style={{ display: 'flex', alignItems: 'center', cursor: 'pointer', color: 'white' }}>
                <Avatar icon={<UserOutlined />} src={userInfo?.avatar} />
                <span style={{ marginLeft: 8 }}>{userInfo?.username}</span>
              </div>
            </Dropdown>
          ) : (
            <div>
              <Button type="text" icon={<LoginOutlined />} onClick={() => navigate('/login')} style={{ color: 'white' }}>
                登录
              </Button>
              <Button type="text" icon={<UserAddOutlined />} onClick={() => navigate('/register')} style={{ color: 'white' }}>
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