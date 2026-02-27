import request from '../utils/request';

// 用户相关API
export const userApi = {
  // 注册
  register: (data) => request.post('/users/register/', data),
  // 登录
  login: (data) => request.post('/users/login/', data),
  // 获取用户信息
  getProfile: () => request.get('/users/profile/'),
  // 更新用户信息
  updateProfile: (data) => request.put('/users/update_profile/', data),
};

// 地址相关API
export const addressApi = {
  // 获取地址列表
  getList: () => request.get('/addresses/'),
  // 添加地址
  add: (data) => request.post('/addresses/', data),
  // 更新地址
  update: (id, data) => request.put(`/addresses/${id}/`, data),
  // 删除地址
  delete: (id) => request.delete(`/addresses/${id}/`),
  // 设置默认地址
  setDefault: (id) => request.post(`/addresses/${id}/set_default/`),
  // 获取默认地址
  getDefault: () => request.get('/addresses/default_address/'),
};

// 商品相关API
export const productApi = {
  // 获取分类树形结构
  getCategoryTree: () => request.get('/categories/tree/'),
  // 获取商品列表
  getList: (params) => request.get('/products/', { params }),
  // 获取热门商品
  getHotProducts: () => request.get('/products/hot_products/'),
  // 搜索商品
  search: (params) => request.get('/products/search/', { params }),
  // 获取商品详情
  getDetail: (id) => request.get(`/products/${id}/`),
  // 获取轮播图
  getBanners: () => request.get('/banners/active_banners/'),
};

// 客服消息API
export const messageApi = {
  // 发送消息
  send: (data) => request.post('/messages/', data),
  // 获取消息列表
  getList: (params) => request.get('/messages/', { params }),
  // 标记消息已读
  markRead: (id) => request.post(`/messages/${id}/mark_read/`),
  // 回复消息（管理员）
  reply: (id, data) => request.post(`/messages/${id}/reply/`, data),
};

// 购物车相关API
export const cartApi = {
  // 获取购物车列表
  getList: () => request.get('/cart-items/'),
  // 添加商品到购物车
  add: (data) => request.post('/cart-items/', data),
  // 更新购物车商品数量
  updateQuantity: (id, data) => request.post(`/cart-items/${id}/update_quantity/`, data),
  // 切换选中状态
  toggleSelect: (id) => request.post(`/cart-items/${id}/toggle_select/`),
  // 全选/取消全选
  selectAll: () => request.post('/cart-items/select_all/'),
  unselectAll: () => request.post('/cart-items/unselect_all/'),
  // 获取购物车汇总
  getSummary: () => request.get('/cart-items/summary/'),
  // 获取选中的商品
  getSelectedItems: () => request.get('/cart-items/selected_items/'),
  // 删除购物车项
  delete: (id) => request.delete(`/cart-items/${id}/`),
};

// 订单相关API
export const orderApi = {
  // 创建订单
  create: (data) => request.post('/orders/', data),
  // 获取订单列表
  getList: (params) => request.get('/orders/', { params }),
  // 获取订单详情
  getDetail: (id) => request.get(`/orders/${id}/`),
  // 支付订单
  pay: (id) => request.post(`/orders/${id}/pay/`),
  // 取消订单
  cancel: (id) => request.post(`/orders/${id}/cancel/`),
  // 确认收货
  receive: (id) => request.post(`/orders/${id}/receive/`),
  // 商家发货
  delivery: (id) => request.post(`/orders/${id}/delivery/`),
  // 订单统计
  getStatistics: () => request.get('/orders/statistics/'),
};