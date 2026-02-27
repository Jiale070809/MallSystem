import React, { useState } from 'react'; // 补全 React 和 useState 导入！
import { Card, Form, Input, Button, message, Row, Col } from 'antd';
import { UserOutlined, MobileOutlined, LockOutlined, MailOutlined } from '@ant-design/icons';
import { Link, useNavigate } from 'react-router-dom';
import { userApi } from '../api';

const Register = () => {
  const navigate = useNavigate();
  const [loading, setLoading] = useState(false);

  const onFinish = async (values) => {
    try {
      setLoading(true);
      await userApi.register({
        username: values.username,
        phone: values.phone,
        email: values.email,
        password: values.password,
        password_confirm: values.confirm
      });
      message.success('注册成功，请登录');
      navigate('/login');
    } catch (error) {
      message.error('注册失败，请检查信息');
    } finally {
      setLoading(false);
    }
  };

  return (
    <Row justify="center" align="middle" style={{ minHeight: '100vh' }}>
      <Col xs={20} sm={16} md={12} lg={8} xl={6}>
        <Card title="用户注册" bordered={true}>
          <Form
            name="register"
            onFinish={onFinish}
            autoComplete="off"
            validateMessages={{
              required: '${label}不能为空！',
              equalTo: '两次密码不一致！'
            }}
          >
            <Form.Item
              name="username"
              rules={[{ required: true, message: '请输入用户名！' }]}
            >
              <Input prefix={<UserOutlined />} placeholder="用户名" />
            </Form.Item>

            <Form.Item
              name="phone"
              rules={[{ required: true, message: '请输入手机号！' }]}
            >
              <Input prefix={<MobileOutlined />} placeholder="手机号" />
            </Form.Item>

            <Form.Item
              name="email"
              rules={[{ required: false, type: 'email', message: '邮箱格式错误！' }]}
            >
              <Input prefix={<MailOutlined />} placeholder="邮箱（选填）" />
            </Form.Item>

            <Form.Item
              name="password"
              rules={[{ required: true, message: '请输入密码！' }, { min: 6, message: '密码至少6位！' }]}
            >
              <Input.Password prefix={<LockOutlined />} placeholder="密码" />
            </Form.Item>

            <Form.Item
              name="confirm"
              dependencies={['password']}
              rules={[
                { required: true },
                ({ getFieldValue }) => ({
                  validator(_, value) {
                    if (!value || getFieldValue('password') === value) {
                      return Promise.resolve();
                    }
                    return Promise.reject(new Error('两次密码不一致！'));
                  }
                })
              ]}
            >
              <Input.Password prefix={<LockOutlined />} placeholder="确认密码" />
            </Form.Item>

            <Form.Item>
              <Button type="primary" htmlType="submit" loading={loading} block>
                注册
              </Button>
              <div style={{ textAlign: 'center', marginTop: 16 }}>
                已有账号？<Link to="/login">立即登录</Link>
              </div>
            </Form.Item>
          </Form>
        </Card>
      </Col>
    </Row>
  );
};

export default Register;