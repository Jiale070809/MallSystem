import Cookies from 'js-cookie';

// 统一 Token 存储的 key
const TOKEN_KEY = 'accessToken';
const REFRESH_TOKEN_KEY = 'refreshToken';

// 获取 access token
export function getToken() {
  return Cookies.get(TOKEN_KEY) || localStorage.getItem(TOKEN_KEY) || sessionStorage.getItem(TOKEN_KEY);
}

// 设置 token
export function setToken(token, remember = true) {
  removeToken(); // 清除旧的 token，避免冲突

  if (remember) {
    localStorage.setItem(TOKEN_KEY, token);
    Cookies.set(TOKEN_KEY, token, { expires: 7, path: '/' });
  } else {
    sessionStorage.setItem(TOKEN_KEY, token);
    Cookies.set(TOKEN_KEY, token, { path: '/' });
  }
}

// 获取 refresh token
export function getRefreshToken() {
  return Cookies.get(REFRESH_TOKEN_KEY) || localStorage.getItem(REFRESH_TOKEN_KEY) || sessionStorage.getItem(REFRESH_TOKEN_KEY);
}

// 设置 refresh token
export function setRefreshToken(token, remember = true) {
  if (remember) {
    localStorage.setItem(REFRESH_TOKEN_KEY, token);
    Cookies.set(REFRESH_TOKEN_KEY, token, { expires: 7, path: '/' });
  } else {
    sessionStorage.setItem(REFRESH_TOKEN_KEY, token);
    Cookies.set(REFRESH_TOKEN_KEY, token, { path: '/' });
  }
}

// 验证是否登录
export const isLogin = () => {
  const token = getToken();
  return !!token && token !== 'undefined' && token !== 'null';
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

// 保存用户信息
export function setUserInfo(userInfo) {
  if (userInfo && typeof userInfo === 'object') {
    localStorage.setItem('userInfo', JSON.stringify(userInfo));
  }
}

// 获取用户信息
export function getUserInfo() {
  try {
    const userInfo = localStorage.getItem('userInfo');
    return userInfo ? JSON.parse(userInfo) : null;
  } catch (e) {
    console.error('解析用户信息失败：', e);
    removeUserInfo();
    return null;
  }
}

// 移除用户信息
export function removeUserInfo() {
  localStorage.removeItem('userInfo');
}

// 登出
export function logout() {
  removeToken();
  removeUserInfo();
}