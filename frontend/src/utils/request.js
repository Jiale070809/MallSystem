import axios from 'axios';
import { message } from 'antd';
import { getToken, removeToken } from './auth';
import { useNavigate } from 'react-router-dom';

// 创建axios实例
const service = axios.create({
  baseURL: 'http://localhost:8000/api',
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json;charset=utf-8'
  }
});

// 请求拦截器
service.interceptors.request.use(
  (config) => {
    // 添加token
    const token = getToken();
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    console.error('请求错误:', error);
    return Promise.reject(error);
  }
);

// 响应拦截器
service.interceptors.response.use(
  (response) => {
    return response.data;
  },
  (error) => {
    console.error('响应错误:', error);

    // 处理401未授权
    if (error.response && error.response.status === 401) {
      removeToken();
      message.error('登录已过期，请重新登录');
      // 跳转到登录页
      window.location.href = '/login';
    }

    // 提取错误信息
    const errMsg = error.response?.data?.message || error.message || '请求失败';
    message.error(errMsg);

    return Promise.reject(error);
  }
);

export default service;