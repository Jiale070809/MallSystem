import { createBrowserRouter, Navigate } from 'react-router-dom';
import LayoutPage from '../pages/Layout';
import Home from '../pages/Home';
import Login from '../pages/Login';
import Register from '../pages/Register';
import Profile from '../pages/Profile';
import ProductList from '../pages/ProductList';
import ProductDetail from '../pages/ProductDetail';
import Cart from '../pages/Cart';
import OrderCreate from '../pages/OrderCreate';
import OrderList from '../pages/OrderList';
import OrderDetail from '../pages/OrderDetail';
import { isLogin } from '../utils/auth';

const PrivateRoute = ({ children }) => {
  return isLogin() ? children : <Navigate to="/login" replace />;
};

const router = createBrowserRouter([
  // 1. 独立页面：登录、注册（不包含顶部导航栏）
  {
    path: '/login',
    element: <Login />
  },
  {
    path: '/register',
    element: <Register />
  },

  // 2. 带导航栏的页面（LayoutPage 包裹）
  {
    path: '/',
    element: <LayoutPage />,
    children: [
      { index: true, element: <Home /> },
      { path: 'products', element: <ProductList /> },
      { path: 'product/:id', element: <ProductDetail /> },
      { path: 'cart', element: <PrivateRoute><Cart /></PrivateRoute> },
      { path: 'order/create', element: <PrivateRoute><OrderCreate /></PrivateRoute> },
      { path: 'orders', element: <PrivateRoute><OrderList /></PrivateRoute> },
      { path: 'order/:id', element: <PrivateRoute><OrderDetail /></PrivateRoute> },
      { path: 'profile', element: <PrivateRoute><Profile /></PrivateRoute> }
    ]
  },

  // 3. 404 重定向
  { path: '*', element: <Navigate to="/" replace /> }
]);

export default router;