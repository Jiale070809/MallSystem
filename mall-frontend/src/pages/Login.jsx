import React, { useState, useEffect } from 'react';
import { Form, Input, Button, Card, Tabs, message, Row, Col } from 'antd';
import { UserOutlined, LockOutlined, MobileOutlined, CodeOutlined } from '@ant-design/icons';
import { useNavigate, Link } from 'react-router-dom';
import { userApi } from '../api/index';
import { setToken, setRefreshToken, setUserInfo, logout } from '../utils/auth';

const Login = () => {
  const navigate = useNavigate();
  const [loading, setLoading] = useState(false);
  const [countdown, setCountdown] = useState(0);
  const [sendBtnText, setSendBtnText] = useState('获取验证码');
  const [sendBtnDisabled, setSendBtnDisabled] = useState(false);
  const [activeTab, setActiveTab] = useState('sms'); // 默认短信登录

  const [passwordForm] = Form.useForm();
  const [smsForm] = Form.useForm();

  // 清空登录态
  useEffect(() => {
    logout();
  }, []);

  // 发送验证码
  const handleSendSmsCode = async () => {
    try {
      const phone = smsForm.getFieldValue('phone');
      if (!phone) {
        message.warning('请输入手机号');
        return;
      }
      const phoneReg = /^1[3-9]\d{9}$/;
      if (!phoneReg.test(phone)) {
        message.error('请输入有效的11位手机号');
        return;
      }
      await userApi.sendSmsCode({ phone });
      message.success('验证码已发送（请查看后端终端！）');
      setCountdown(60);
      setSendBtnDisabled(true);
    } catch (error) {
      console.error('发送验证码失败：', error);
      message.error(error.response?.data?.message || '验证码发送失败，请稍后重试');
    }
  };

  // 密码登录
  const handlePasswordLogin = async (values) => {
    try {
      setLoading(true);
      const res = await userApi.login({
        username: values.username,
        password: values.password
      });
      setToken(res.access, true);
      setRefreshToken(res.refresh, true);
      setUserInfo(res.user);
      message.success('登录成功！正在跳转到首页...');
      setTimeout(() => {
        navigate('/', { replace: true });
      }, 1500);
    } catch (error) {
      console.error('密码登录失败：', error);
      message.error(error.response?.data?.message || '用户名/手机号或密码错误');
    } finally {
      setLoading(false);
    }
  };

  // 短信登录
  const handleSmsLogin = async (values) => {
    try {
      setLoading(true);
      const res = await userApi.loginBySms({
        phone: values.phone,
        code: values.code
      });
      setToken(res.access, true);
      setRefreshToken(res.refresh, true);
      setUserInfo(res.user);
      message.success('登录成功！正在跳转到首页...');
      setTimeout(() => {
        navigate('/', { replace: true });
      }, 1500);
    } catch (error) {
      console.error('短信登录失败：', error);
      const errors = error.response?.data?.errors || {};
      if (errors.phone) {
        message.error(`手机号错误：${errors.phone[0]}`);
      } else if (errors.code) {
        message.error(`验证码错误：${errors.code[0]}`);
      } else {
        message.error(error.response?.data?.message || '手机号或验证码错误');
      }
    } finally {
      setLoading(false);
    }
  };

  // 验证码倒计时
  useEffect(() => {
    let timer = null;
    if (countdown > 0) {
      timer = setInterval(() => {
        setCountdown(prev => {
          if (prev === 1) {
            clearInterval(timer);
            setSendBtnText('获取验证码');
            setSendBtnDisabled(false);
            return 0;
          }
          setSendBtnText(`${prev - 1}秒后重新获取`);
          return prev - 1;
        });
      }, 1000);
    }
    return () => clearInterval(timer);
  }, [countdown]);

  return (
    <Row justify="center" align="middle" style={{ minHeight: '100vh', background: '#f0f2f5' }}>
      <Col xs={22} sm={18} md={12} lg={10} xl={8}>
        <Card title="用户登录" variant="bordered">
          <Tabs activeKey={activeTab} onChange={setActiveTab} centered>
            {/* 短信登录 */}
            <Tabs.TabPane tab="短信登录" key="sms">
              <Form
                form={smsForm}
                name="sms_login"
                onFinish={handleSmsLogin}
                size="large"
                autoComplete="off"
              >
                <Form.Item
                  name="phone"
                  rules={[
                    { required: true, message: '请输入手机号' },
                    { pattern: /^1[3-9]\d{9}$/, message: '请输入有效的11位手机号' }
                  ]}
                >
                  <Input
                    prefix={<MobileOutlined />}
                    placeholder="请输入你的手机号码"
                    maxLength={11}
                  />
                </Form.Item>
                <Form.Item
                  name="code"
                  rules={[
                    { required: true, message: '请输入4位验证码' },
                    { pattern: /^\d{4}$/, message: '请输入有效的4位数字验证码' }
                  ]}
                >
                  <div style={{ display: 'flex', gap: 8 }}>
                    <Input
                      prefix={<CodeOutlined />}
                      placeholder="请输入验证码"
                      maxLength={4}
                      style={{ flex: 1 }}
                    />
                    <Button
                      type="default"
                      onClick={handleSendSmsCode}
                      disabled={sendBtnDisabled}
                      style={{ whiteSpace: 'nowrap' }}
                    >
                      {sendBtnText}
                    </Button>
                  </div>
                </Form.Item>
                <Form.Item>
                  <Button type="primary" htmlType="submit" loading={loading} block size="large">
                    短信登录
                  </Button>
                </Form.Item>
              </Form>
            </Tabs.TabPane>

            {/* 密码登录 */}
            <Tabs.TabPane tab="密码登录" key="password">
              <Form
                form={passwordForm}
                name="password_login"
                onFinish={handlePasswordLogin}
                size="large"
                autoComplete="off"
              >
                <Form.Item
                  name="username"
                  rules={[{ required: true, message: '请输入用户名/手机号' }]}
                >
                  <Input
                    prefix={<UserOutlined />}
                    placeholder="用户名/手机号"
                  />
                </Form.Item>
                <Form.Item
                  name="password"
                  rules={[{ required: true, message: '请输入密码' }]}
                >
                  <Input.Password
                    prefix={<LockOutlined />}
                    placeholder="密码"
                  />
                </Form.Item>
                <Form.Item>
                  <Button type="primary" htmlType="submit" loading={loading} block size="large">
                    密码登录
                  </Button>
                </Form.Item>
              </Form>
            </Tabs.TabPane>
          </Tabs>
          <div style={{ textAlign: 'center', marginTop: 16 }}>
            还没有账号？<Link to="/register">立即注册</Link>
          </div>
        </Card>
      </Col>
    </Row>
  );
};

export default Login;