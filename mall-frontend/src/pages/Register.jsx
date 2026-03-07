import React, { useState, useEffect } from 'react';
import { Form, Input, Button, Card, message, Row, Col, Checkbox } from 'antd';
import { MobileOutlined, CodeOutlined } from '@ant-design/icons';
import { useNavigate, Link } from 'react-router-dom';
import { userApi } from '../api/index';
import { setToken, setRefreshToken, setUserInfo } from '../utils/auth';

const Register = () => {
  const navigate = useNavigate();
  const [loading, setLoading] = useState(false);
  const [countdown, setCountdown] = useState(0);
  const [sendBtnText, setSendBtnText] = useState('获取验证码');
  const [sendBtnDisabled, setSendBtnDisabled] = useState(false);
  const [form] = Form.useForm();

  // 发送验证码
  const handleSendSmsCode = async () => {
    try {
      const phone = form.getFieldValue('phone');
      if (!phone) {
        message.warning('请输入手机号');
        return;
      }
      // 前端验证手机号格式
      const phoneReg = /^1[3-9]\d{9}$/;
      if (!phoneReg.test(phone)) {
        message.error('请输入有效的11位手机号');
        return;
      }
      // 发送验证码请求
      await userApi.sendSmsCode({ phone });
      message.success('验证码已发送（请查看后端终端！）');
      setCountdown(60);
      setSendBtnDisabled(true);
    } catch (error) {
      console.error('发送验证码失败：', error);
      message.error(error.response?.data?.message || '验证码发送失败，请稍后重试');
    }
  };

  // 处理注册
  const handleRegister = async (values) => {
    try {
      setLoading(true);
      const res = await userApi.register({
        phone: values.phone,
        code: values.code
      });
      // 存储登录态
      setToken(res.data.access, true);
      setRefreshToken(res.data.refresh, true);
      setUserInfo(res.data.user);
      message.success('注册成功！正在跳转到首页...');
      setTimeout(() => {
        navigate('/', { replace: true });
      }, 1500);
    } catch (error) {
      console.error('注册失败：', error);
      const errors = error.response?.data?.errors || {};
      if (errors.phone) {
        message.error(`手机号错误：${errors.phone[0]}`);
      } else if (errors.code) {
        message.error(`验证码错误：${errors.code[0]}`);
      } else {
        message.error(error.response?.data?.message || '注册失败，请稍后重试');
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
        <Card title="用户注册" variant="bordered">
          <Form
            form={form}
            name="register"
            onFinish={handleRegister}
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
            <Form.Item
              name="agree"
              valuePropName="checked"
              rules={[{ required: true, message: '请阅读并同意协议' }]}
            >
              <Checkbox>
                已阅读并同意<a href="#" style={{ color: '#1890ff' }}>用户协议</a>和<a href="#" style={{ color: '#1890ff' }}>隐私政策</a>
              </Checkbox>
            </Form.Item>
            <Form.Item>
              <Button type="primary" htmlType="submit" loading={loading} block size="large">
                同意并注册
              </Button>
            </Form.Item>
            <div style={{ textAlign: 'center' }}>
              已有账号？<Link to="/login">立即登录</Link>
            </div>
          </Form>
        </Card>
      </Col>
    </Row>
  );
};

export default Register;