import { Table, Button, Tag, Space } from 'antd';
import { useEffect, useState } from 'react';
import { orderApi } from '../api';
import { useNavigate } from 'react-router-dom';

const OrderList = () => {
  const [orders, setOrders] = useState([]);
  const navigate = useNavigate();

  // 获取订单列表
  useEffect(() => {
    orderApi.getOrders().then(res => setOrders(res));
  }, []);

  // 订单状态标签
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

  // 表格列配置
  const columns = [
    {
      title: '订单编号',
      dataIndex: 'order_number',
      key: 'order_number'
    },
    {
      title: '创建时间',
      dataIndex: 'created_at',
      key: 'created_at'
    },
    {
      title: '总金额',
      dataIndex: 'total_amount',
      key: 'total_amount',
      render: (amount) => `¥${amount}`
    },
    {
      title: '状态',
      dataIndex: 'status',
      key: 'status',
      render: (status) => getStatusTag(status)
    },
    {
      title: '操作',
      key: 'action',
      render: (_, record) => (
        <Space>
          <Button onClick={() => navigate(`/order/${record.id}`)}>查看详情</Button>
          {record.status === 'pending' && (
            <Button type="primary" onClick={() => orderApi.payOrder(record.id)}>支付</Button>
          )}
          {record.status === 'pending' && (
            <Button danger onClick={() => orderApi.cancelOrder(record.id)}>取消</Button>
          )}
          {record.status === 'shipped' && (
            <Button onClick={() => orderApi.receiveOrder(record.id)}>确认收货</Button>
          )}
        </Space>
      )
    }
  ];

  return (
    <div>
      <h2>我的订单</h2>
      <Table
        columns={columns}
        dataSource={orders}
        rowKey="id"
        pagination={{ pageSize: 10 }}
      />
    </div>
  );
};

export default OrderList;