import { Card, Form, Input, Button, message } from 'antd';
import { useState, useEffect } from 'react';
import { userApi } from '../api';

const Profile = () => {
  const [form] = Form.useForm();
  const [loading, setLoading] = useState(false);

  // 获取个人信息
  useEffect(() => {
    userApi.getProfile().then(res => {
      form.setFieldsValue({
        username: res.username,
        phone: res.phone,
        email: res.email
      });
    });
  }, [form]);

  // 更新个人信息
  const onFinish = async (values) => {
    try {
      setLoading(true);
      await userApi.updateProfile(values);
      message.success('更新成功');
    } catch (error) {
      message.error('更新失败');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div>
      <h2>个人中心</h2>
      <Card>
        <Form form={form} layout="vertical" onFinish={onFinish}>
          <Form.Item name="username" label="用户名">
            <Input disabled />
          </Form.Item>
          <Form.Item name="phone" label="手机号">
            <Input disabled />
          </Form.Item>
          <Form.Item name="email" label="邮箱">
            <Input />
          </Form.Item>
          <Form.Item>
            <Button type="primary" htmlType="submit" loading={loading}>
              保存修改
            </Button>
          </Form.Item>
        </Form>
      </Card>
    </div>
  );
};

export default Profile;