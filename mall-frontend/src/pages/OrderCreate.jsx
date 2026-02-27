import { Form, Select, Button, Card, List, message } from 'antd';
import { useEffect, useState } from 'react';
import { cartApi, userApi, orderApi } from '../api';
import { useNavigate } from 'react-router-dom';

const OrderCreate = () => {
  const [form] = Form.useForm();
  const [selectedItems, setSelectedItems] = useState([]);
  const [addresses, setAddresses] = useState([]);
  const [summary, setSummary] = useState({ selected_price: 0 });
  const [loading, setLoading] = useState(false);
  const navigate = useNavigate();

  // 获取选中商品和地址
  useEffect(() => {
    cartApi.getSelectedItems().then(res => {
      if (res.length === 0) {
        message.warning('请先选择商品');
        navigate('/cart');
      }
      setSelectedItems(res);
    });
    cartApi.getCartSummary().then(res => setSummary(res));
    userApi.getAddresses().then(res => setAddresses(res));
    userApi.getDefaultAddress().then(res => {
      if (res.id) {
        form.setFieldsValue({ address: res.id });
      }
    }).catch(() => {});
  }, [navigate, form]);

  // 创建订单
  const onFinish = async (values) => {
    try {
      setLoading(true);
      const res = await orderApi.createOrder({
        address: values.address,
        remark: values.remark
      });
      message.success('订单创建成功');
      navigate(`/order/${res.id}`);
    } catch (error) {
      message.error('创建订单失败');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div>
      <h2>提交订单</h2>
      <div style={{ display: 'flex', gap: 20 }}>
        {/* 商品列表 */}
        <div style={{ flex: 2 }}>
          <Card title="商品清单">
            <List
              dataSource={selectedItems}
              renderItem={item => (
                <List.Item>
                  <img
                    src={item.product.cover_image}
                    alt={item.product.name}
                    style={{ width: '80px', height: '80px', marginRight: 16 }}
                  />
                  <div>
                    <h4>{item.product.name}</h4>
                    <div>
                      <span>单价：¥{item.product.price}</span>
                      <span style={{ margin: '0 16px' }}>数量：{item.quantity}</span>
                      <span style={{ color: 'red' }}>小计：¥{item.total_price}</span>
                    </div>
                  </div>
                </List.Item>
              )}
            />
          </Card>

          {/* 收货地址 */}
          <Card title="收货地址" style={{ marginTop: 16 }}>
            <Form form={form} layout="vertical" onFinish={onFinish}>
              <Form.Item
                name="address"
                label="选择地址"
                rules={[{ required: true, message: '请选择收货地址' }]}
              >
                <Select style={{ width: '100%' }}>
                  {addresses.map(addr => (
                    <Select.Option key={addr.id} value={addr.id}>
                      {addr.receiver} {addr.phone} | {addr.province}{addr.city}{addr.district}{addr.detail_address}
                    </Select.Option>
                  ))}
                </Select>
              </Form.Item>

              <Form.Item name="remark" label="备注">
                <textarea placeholder="输入备注信息（选填）" style={{ width: '100%', minHeight: '80px' }} />
              </Form.Item>

              <Form.Item>
                <Button type="primary" htmlType="submit" loading={loading} block size="large">
                  提交订单
                </Button>
              </Form.Item>
            </Form>
          </Card>
        </div>

        {/* 订单汇总 */}
        <div style={{ flex: 1 }}>
          <Card title="订单汇总">
            <div style={{ fontSize: '16px', marginBottom: 8 }}>
              <span>商品总价：</span>
              <span style={{ float: 'right' }}>¥{summary.selected_price}</span>
            </div>
            <div style={{ fontSize: '16px', marginBottom: 8 }}>
              <span>运费：</span>
              <span style={{ float: 'right' }}>¥0</span>
            </div>
            <div style={{ fontSize: '20px', fontWeight: 'bold', color: 'red', marginTop: 16 }}>
              <span>实付款：</span>
              <span style={{ float: 'right' }}>¥{summary.selected_price}</span>
            </div>
          </Card>
        </div>
      </div>
    </div>
  );
};

export default OrderCreate;