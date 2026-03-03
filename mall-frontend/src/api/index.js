import request from '../utils/request';

// 用户模块
export const userApi = {
  // 注册
  register: (data) => request.post('/users/register/', data),
  // 登录（获取 Token）
  login: (data) => request.post('/token/', data),
  // 获取个人信息（保留原有 getProfile，新增 profile 别名，兼容 Layout 调用）
  getProfile: () => request.get('/users/profile/'),
  profile: () => request.get('/users/profile/'), // 新增这行！
  // 更新个人信息
  updateProfile: (data) => request.put('/users/update_profile/', data),
  // 获取地址列表
  getAddresses: () => request.get('/addresses/'),
  // 添加地址
  addAddress: (data) => request.post('/addresses/', data),
  // 设置默认地址
  setDefaultAddress: (id) => request.post(`/addresses/${id}/set_default/`),
  // 获取默认地址
  getDefaultAddress: () => request.get('/addresses/default_address/')
};

// 商品模块
export const productApi = {
  // 获取分类列表
  getCategories: () => request.get('/categories/'),
  // 获取商品列表
  getProducts: (params) => request.get('/products/', { params }),
  // 商品搜索
  searchProducts: (keyword) => request.get(`/products/search/?keyword=${keyword}`),
  // 获取热门商品
  getHotProducts: () => request.get('/products/hot_products/'),
  // 获取轮播图
  getBanners: () => request.get('/banners/active_banners/')
};

// 购物车模块
export const cartApi = {
  // 获取购物车列表
  getCartItems: () => request.get('/cart-items/'),
  // 添加商品到购物车
  addCartItem: (data) => request.post('/cart-items/', data),
  // 更新商品数量
  updateQuantity: (id, data) => request.post(`/cart-items/${id}/update_quantity/`, data),
  // 切换选中状态
  toggleSelect: (id) => request.post(`/cart-items/${id}/toggle_select/`),
  // 全选/取消全选
  selectAll: () => request.post('/cart-items/select_all/'),
  unselectAll: () => request.post('/cart-items/unselect_all/'),
  // 获取购物车汇总
  getCartSummary: () => request.get('/cart-items/summary/'),
  // 获取选中的商品
  getSelectedItems: () => request.get('/cart-items/selected_items/'),
  // 删除购物车商品（补全这个方法！）
  deleteCartItem: (id) => request.delete(`/cart-items/${id}/`)
};

// 订单模块
export const orderApi = {
  // 创建订单
  createOrder: (data) => request.post('/orders/', data),
  // 获取订单列表
  getOrders: (params) => request.get('/orders/', { params }),
  // 订单支付
  payOrder: (id) => request.post(`/orders/${id}/pay/`),
  // 确认收货
  receiveOrder: (id) => request.post(`/orders/${id}/receive/`),
  // 取消订单
  cancelOrder: (id) => request.post(`/orders/${id}/cancel/`)
};