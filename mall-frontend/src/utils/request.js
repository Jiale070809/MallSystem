import axios from 'axios';
import { getToken, removeToken } from './auth'; // 直接导入 removeToken，避免动态 import
import { message } from 'antd';

// 创建 axios 实例
const request = axios.create({
  baseURL: 'http://localhost:8000/api/',
  timeout: 5000,
  // 优化1：允许跨域携带 Cookie（和后端 CORS_ALLOW_CREDENTIALS 匹配）
  withCredentials: true,
  // 优化2：设置默认请求头类型，避免后端解析失败
  headers: {
    'Content-Type': 'application/json;charset=utf-8'
  }
});

// 请求拦截器：在发送请求前自动添加 Token
request.interceptors.request.use(
  (config) => {
    const token = getToken();
    if (token) {
      // 核心：确保 Token 格式正确（排除空值/无效值）
      const validToken = token.trim();
      if (validToken) {
        config.headers.Authorization = `Bearer ${validToken}`;
      }
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// 响应拦截器：处理 401 等错误
request.interceptors.response.use(
  (response) => {
    return response.data;
  },
  (error) => {
    // 优化3：
    // 1. 避免重复弹错（先关闭已有 message）
    // 2. 直接导入 removeToken，避免动态 import 可能的延迟
    // 3. 区分 401（未登录/Token 过期）和其他错误
    message.destroy(); // 清除之前的错误提示

    if (error.response) {
      const { status, data } = error.response;
      if (status === 401) {
        message.error('登录已过期，请重新登录');
        removeToken(); // 直接调用，无需动态 import
        // 避免重复跳转（当前不在登录页时才跳转）
        if (!window.location.pathname.includes('/login')) {
          window.location.href = '/login';
        }
      } else {
        // 优先显示后端返回的错误信息，其次是通用提示
        const errMsg = data?.message || data?.detail || `请求失败（${status}）`;
        message.error(errMsg);
      }
    } else if (error.message.includes('timeout')) {
      message.error('请求超时，请检查网络或后端服务');
    } else {
      message.error('网络异常，请稍后重试');
    }
    return Promise.reject(error);
  }
);

export default request;