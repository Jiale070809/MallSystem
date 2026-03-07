import request from '../utils/request';

// 用户模块（完全匹配你的路由）
export const userApi = {
  // 发送验证码（匹配 /api/users/send_sms_code/）
  sendSmsCode: (data) => request.post('/users/send_sms_code/', data),
  // 短信登录（匹配 /api/users/login_by_sms/）
  loginBySms: (data) => request.post('/users/login_by_sms/', data),
  // 手机号注册（匹配 /api/users/register_by_phone/，替换原 /users/register/）
  register: (data) => request.post('/users/register_by_phone/', data),
  // 密码登录（JWT自带 /api/token/）
  login: (data) => request.post('/token/', data),
  // 获取个人信息（匹配 /api/users/profile/）
  getProfile: () => request.get('/users/profile/'),
  profile: () => request.get('/users/profile/'),
  // 更新个人信息（匹配 /api/users/update_profile/）
  updateProfile: (data) => request.put('/users/update_profile/', data),
  // 地址相关（匹配你的路由）
  getAddresses: () => request.get('/addresses/'),
  addAddress: (data) => request.post('/addresses/', data),
  setDefaultAddress: (id) => request.post(`/addresses/${id}/set_default/`),
  getDefaultAddress: () => request.get('/addresses/default_address/')
};

// 其他模块（商品/购物车/订单）保持不变
export const productApi = {
  getCategories: () => request.get('/categories/'),
  getProducts: (params) => request.get('/products/', { params }),
  searchProducts: (keyword) => request.get(`/products/search/?keyword=${keyword}`),
  getHotProducts: () => request.get('/products/hot_products/'),
  getBanners: () => request.get('/banners/active_banners/')
};

export const cartApi = {
  getCartItems: () => request.get('/cart-items/'),
  addCartItem: (data) => request.post('/cart-items/', data),
  updateQuantity: (id, data) => request.post(`/cart-items/${id}/update_quantity/`, data),
  toggleSelect: (id) => request.post(`/cart-items/${id}/toggle_select/`),
  selectAll: () => request.post('/cart-items/select_all/'),
  unselectAll: () => request.post('/cart-items/unselect_all/'),
  getCartSummary: () => request.get('/cart-items/summary/'),
  getSelectedItems: () => request.get('/cart-items/selected_items/'),
  deleteCartItem: (id) => request.delete(`/cart-items/${id}/`)
};

export const orderApi = {
  createOrder: (data) => request.post('/orders/', data),
  getOrders: (params) => request.get('/orders/', { params }),
  payOrder: (id) => request.post(`/orders/${id}/pay/`),
  receiveOrder: (id) => request.post(`/orders/${id}/receive/`),
  cancelOrder: (id) => request.post(`/orders/${id}/cancel/`)
};