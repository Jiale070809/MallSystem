import Cookies from 'js-cookie';

// 核心修复：统一 Token 存储的 key（和后端 JWT 配置、前端请求拦截器保持一致）
const TOKEN_KEY = 'accessToken';       // 原 access_token → 改为 accessToken，和前端调用逻辑匹配
const REFRESH_TOKEN_KEY = 'refreshToken';

// 获取 access token（优先 Cookie，兼容 localStorage/sessionStorage）
export function getToken() {
  return Cookies.get(TOKEN_KEY) || localStorage.getItem(TOKEN_KEY) || sessionStorage.getItem(TOKEN_KEY);
}

// 设置 token（优化：默认记住7天，登录时无需传 remember）
export function setToken(token, remember = true) {
  // 清除旧的 token，避免冲突
  removeToken();

  if (remember) {
    localStorage.setItem(TOKEN_KEY, token);
    Cookies.set(TOKEN_KEY, token, { expires: 7, path: '/' }); // 增加 path: '/'，确保全站可读取
  } else {
    sessionStorage.setItem(TOKEN_KEY, token);
    Cookies.set(TOKEN_KEY, token, { path: '/' });
  }
}

// 获取 refresh token
export function getRefreshToken() {
  return Cookies.get(REFRESH_TOKEN_KEY) || localStorage.getItem(REFRESH_TOKEN_KEY) || sessionStorage.getItem(REFRESH_TOKEN_KEY);
}

// 设置 refresh token（和 access token 保持一致的存储策略）
export function setRefreshToken(token, remember = true) {
  removeToken(); // 清除旧的 refresh token

  if (remember) {
    localStorage.setItem(REFRESH_TOKEN_KEY, token);
    Cookies.set(REFRESH_TOKEN_KEY, token, { expires: 7, path: '/' });
  } else {
    sessionStorage.setItem(REFRESH_TOKEN_KEY, token);
    Cookies.set(REFRESH_TOKEN_KEY, token, { path: '/' });
  }
}

// 验证是否登录（核心：基于 getToken 结果，确保逻辑统一）
export const isLogin = () => {
  const token = getToken();
  return !!token && token !== 'undefined' && token !== 'null'; // 排除无效值
};

// 移除所有 token
export function removeToken() {
  localStorage.removeItem(TOKEN_KEY);
  localStorage.removeItem(REFRESH_TOKEN_KEY);
  sessionStorage.removeItem(TOKEN_KEY);
  sessionStorage.removeItem(REFRESH_TOKEN_KEY);
  Cookies.remove(TOKEN_KEY, { path: '/' });
  Cookies.remove(REFRESH_TOKEN_KEY, { path: '/' });
}

// 保存用户信息（优化：增加校验，避免存储无效数据）
export function setUserInfo(userInfo) {
  if (userInfo && typeof userInfo === 'object') {
    localStorage.setItem('userInfo', JSON.stringify(userInfo));
  }
}

// 获取用户信息（优化：容错处理，避免 JSON 解析失败）
export function getUserInfo() {
  try {
    const userInfo = localStorage.getItem('userInfo');
    return userInfo ? JSON.parse(userInfo) : null;
  } catch (e) {
    console.error('解析用户信息失败：', e);
    removeUserInfo(); // 清除损坏的用户信息
    return null;
  }
}

// 移除用户信息
export function removeUserInfo() {
  localStorage.removeItem('userInfo');
}

// 登出（整合所有清理逻辑）
export function logout() {
  removeToken();
  removeUserInfo();
}