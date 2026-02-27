import { createBrowserRouter, Navigate } from 'react-router-dom';
import Layout from '../pages/Layout';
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

// 路由鉴权：需要登录的页面
const PrivateRoute = ({ children }) => {
  return isLogin() ? children : <Navigate to="/login" />;
};

const router = createBrowserRouter([
  {
    path: '/',
    element: <Layout />,
    children: [
      { path: '', element: <Home /> },
      { path: 'products', element: <ProductList /> },
      { path: 'product/:id', element: <ProductDetail /> },
      { path: 'cart', element: <PrivateRoute><Cart /></PrivateRoute> },
      { path: 'order/create', element: <PrivateRoute><OrderCreate /></PrivateRoute> },
      { path: 'orders', element: <PrivateRoute><OrderList /></PrivateRoute> },
      { path: 'order/:id', element: <PrivateRoute><OrderDetail /></PrivateRoute> },
      { path: 'profile', element: <PrivateRoute><Profile /></PrivateRoute> }
    ]
  },
  { path: 'login', element: <Login /> },
  { path: 'register', element: <Register /> },
  { path: '*', element: <Navigate to="/" /> }
]);

export default router;