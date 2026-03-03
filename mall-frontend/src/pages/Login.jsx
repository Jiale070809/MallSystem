import React, { useState } from 'react';
import { Form, Input, Button, Card, message, Row, Col } from 'antd';
import { UserOutlined, LockOutlined } from '@ant-design/icons';
import { useNavigate, Link } from 'react-router-dom';
import { userApi } from '../api';
// 核心修改：导入所有需要的 auth 方法
import { setToken, setRefreshToken, setUserInfo } from '../utils/auth';

const Login = () => {
  const navigate = useNavigate();
  const [loading, setLoading] = useState(false);

  const onFinish = async (values, event) => {
    if (event) {
      event.preventDefault();
      event.stopPropagation();
    }

    try {
      setLoading(true);
      console.log('🚀 开始登录，参数：', values);

      const res = await Promise.race([
        userApi.login({
          username: values.username,
          password: values.password
        }),
        new Promise((_, reject) =>
          setTimeout(() => reject(new Error('登录请求超时，请检查后端服务')), 5000)
        )
      ]);

      console.log('✅ 登录接口返回：', res);

      // 核心修复1：完整校验并存储 Token（access + refresh）和用户信息
      if (!res || !res.access || !res.refresh) {
        throw new Error('登录失败：未获取到完整的 Token 信息');
      }

      // 存储 Access Token（默认记住7天）
      setToken(res.access, true);
      // 存储 Refresh Token
      setRefreshToken(res.refresh, true);
      // 存储用户信息（避免重复请求 profile 接口）
      if (res.user) {
        setUserInfo(res.user);
      }

      message.success('登录成功！即将跳转到首页');

      // 核心修复2：强制跳转，增加兜底逻辑
      setTimeout(() => {
        console.log('🔄 执行跳转到首页');
        navigate('/', { replace: true });
        // 兜底：如果 react-router 跳转失败，用原生跳转
        setTimeout(() => {
          if (window.location.pathname !== '/') {
            window.location.href = '/';
          }
        }, 300);
      }, 500);

    } catch (error) {
      console.error('❌ 登录失败：', error);
      const errorMsg = error.response?.data?.detail
        || error.message
        || '登录失败，请检查账号密码或后端服务';
      message.error(errorMsg);
    } finally {
      setLoading(false);
    }
  };

  return (
    <Row justify="center" align="middle" style={{ minHeight: '100vh', background: '#f0f2f5' }}>
      <Col xs={20} sm={16} md={12} lg={8} xl={6}>
        <Card title="用户登录" variant="bordered">
          <Form
            name="login"
            onFinish={onFinish}
            autoComplete="off"
            onSubmitCapture={(e) => e.preventDefault()}
            // 核心修复3：禁用浏览器自动填充，避免干扰
            autoComplete="new-password"
          >
            <Form.Item
              name="username"
              rules={[{ required: true, message: '请输入用户名或手机号' }]}
            >
              <Input
                prefix={<UserOutlined />}
                placeholder="用户名/手机号"
                autoComplete="username"
              />
            </Form.Item>
            <Form.Item
              name="password"
              rules={[{ required: true, message: '请输入密码' }]}
            >
              <Input.Password
                prefix={<LockOutlined />}
                placeholder="密码"
                autoComplete="current-password"
              />
            </Form.Item>
            <Form.Item>
              <Button type="primary" htmlType="submit" loading={loading} block>
                登录
              </Button>
              <div style={{ textAlign: 'center', marginTop: 16 }}>
                还没有账号？<Link to="/register">立即注册</Link>
              </div>
            </Form.Item>
          </Form>
        </Card>
      </Col>
    </Row>
  );
};

export default Login;