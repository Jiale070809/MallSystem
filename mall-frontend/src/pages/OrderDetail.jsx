import { Card, Descriptions, List, Button, Tag, Space } from 'antd';
import { useEffect, useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { orderApi } from '../api';
import { message } from 'antd';

const OrderDetail = () => {
  const { id } = useParams();
  const [order, setOrder] = useState(null);
  const [loading, setLoading] = useState(false);
  const navigate = useNavigate();

  // 获取订单详情
  useEffect(() => {
    orderApi.getOrders({ id }).then(res => {
      if (res.length > 0) setOrder(res[0]);
    });
  }, [id]);

  if (!order) return <div>加载中...</div>;

  // 订单操作
  const handlePay = async () => {
    try {
      setLoading(true);
      await orderApi.payOrder(id);
      message.success('支付成功');
      navigate('/orders');
    } catch (error) {
      message.error('支付失败');
    } finally {
      setLoading(false);
    }
  };

  const handleCancel = async () => {
    try {
      setLoading(true);
      await orderApi.cancelOrder(id);
      message.success('取消成功');
      navigate('/orders');
    } catch (error) {
      message.error('取消失败');
    } finally {
      setLoading(false);
    }
  };

  const handleReceive = async () => {
    try {
      setLoading(true);
      await orderApi.receiveOrder(id);
      message.success('确认收货成功');
      navigate('/orders');
    } catch (error) {
      message.error('确认收货失败');
    } finally {
      setLoading(false);
    }
  };

  // 状态标签
  const getStatusTag = (status) => {
    const statusMap = {
      'pending': { color: 'orange', text: '待支付' },
      'paid': { color: 'blue', text: '待发货' },
      'shipped': { color: 'cyan', text: '待收货' },
      'completed': { color: 'green', text: '已完成' },
      'cancelled': { color: 'red', text: '已取消' }
    };
    const item = statusMap[status] || { color: 'gray', text: '未知' };
    return <Tag color={item.color}>{item.text}</Tag>;
  };

  return (
    <div>
      <h2>订单详情</h2>

      {/* 订单信息 */}
      <Card title="订单信息" style={{ marginBottom: 16 }}>
        <Descriptions column={2}>
          <Descriptions.Item label="订单编号">{order.order_number}</Descriptions.Item>
          <Descriptions.Item label="订单状态">{getStatusTag(order.status)}</Descriptions.Item>
          <Descriptions.Item label="创建时间">{order.created_at}</Descriptions.Item>
          <Descriptions.Item label="支付时间">{order.paid_at || '未支付'}</Descriptions.Item>
          <Descriptions.Item label="发货时间">{order.shipped_at || '未发货'}</Descriptions.Item>
          <Descriptions.Item label="完成时间">{order.completed_at || '未完成'}</Descriptions.Item>
          <Descriptions.Item label="总金额" span={2}>
            <span style={{ color: 'red', fontSize: '18px' }}>¥{order.total_amount}</span>
          </Descriptions.Item>
        </Descriptions>
      </Card>

      {/* 收货地址 */}
      <Card title="收货地址" style={{ marginBottom: 16 }}>
        <Descriptions column={1}>
          <Descriptions.Item label="收货人">{order.address?.receiver}</Descriptions.Item>
          <Descriptions.Item label="联系电话">{order.address?.phone}</Descriptions.Item>
          <Descriptions.Item label="地址">{order.address?.province}{order.address?.city}{order.address?.district}{order.address?.detail_address}</Descriptions.Item>
        </Descriptions>
      </Card>

      {/* 商品清单 */}
      <Card title="商品清单">
        <List
          dataSource={order.items}
          renderItem={item => (
            <List.Item>
              <img
                src={item.product?.cover_image}
                alt={item.product?.name}
                style={{ width: '80px', height: '80px', marginRight: 16 }}
              />
              <div>
                <h4>{item.product?.name}</h4>
                <div>
                  <span>单价：¥{item.product?.price}</span>
                  <span style={{ margin: '0 16px' }}>数量：{item.quantity}</span>
                  <span style={{ color: 'red' }}>小计：¥{item.total_price}</span>
                </div>
              </div>
            </List.Item>
          )}
        />
      </Card>

      {/* 操作按钮 */}
      <div style={{ marginTop: 24, textAlign: 'right' }}>
        <Space>
          <Button onClick={() => navigate('/orders')}>返回订单列表</Button>
          {order.status === 'pending' && (
            <Button type="primary" loading={loading} onClick={handlePay}>支付订单</Button>
          )}
          {order.status === 'pending' && (
            <Button danger loading={loading} onClick={handleCancel}>取消订单</Button>
          )}
          {order.status === 'shipped' && (
            <Button type="primary" loading={loading} onClick={handleReceive}>确认收货</Button>
          )}
        </Space>
      </div>
    </div>
  );
};

export default OrderDetail;