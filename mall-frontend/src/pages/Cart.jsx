import { Table, Button, InputNumber, message, Space } from 'antd';
import { CheckOutlined, CloseOutlined, DeleteOutlined } from '@ant-design/icons';
import { useEffect, useState } from 'react';
import { cartApi } from '../api';
import { useNavigate } from 'react-router-dom';

const Cart = () => {
  const [cartItems, setCartItems] = useState([]);
  const [summary, setSummary] = useState({
    total_items: 0,
    total_price: 0,
    selected_items: 0,
    selected_price: 0
  });
  const navigate = useNavigate();

  // 获取购物车数据
  const fetchCartData = () => {
    cartApi.getCartItems().then(res => setCartItems(res));
    cartApi.getCartSummary().then(res => setSummary(res));
  };

  useEffect(() => {
    fetchCartData();
  }, []);

  // 更新数量
  const handleUpdateQuantity = (id, quantity) => {
    cartApi.updateQuantity(id, { quantity }).then(() => {
      fetchCartData();
      message.success('数量更新成功');
    });
  };

  // 切换选中状态
  const handleToggleSelect = (id) => {
    cartApi.toggleSelect(id).then(() => fetchCartData());
  };

  // 全选/取消全选
  const handleSelectAll = () => {
    cartApi.selectAll().then(() => fetchCartData());
  };

  const handleUnselectAll = () => {
    cartApi.unselectAll().then(() => fetchCartData());
  };

  // 删除商品
  const handleDelete = (id) => {
    cartApi.deleteCartItem(id).then(() => {
      fetchCartData();
      message.success('删除成功');
    });
  };

  // 去结算
  const handleCheckout = () => {
    if (summary.selected_items === 0) {
      message.warning('请选择商品');
      return;
    }
    navigate('/order/create');
  };

  // 表格列配置
  const columns = [
    {
      title: '选择',
      dataIndex: 'selected',
      key: 'selected',
      render: (selected, record) => (
        <Button
          type="text"
          icon={selected ? <CheckOutlined /> : <CloseOutlined />}
          onClick={() => handleToggleSelect(record.id)}
        />
      )
    },
    {
      title: '商品图片',
      dataIndex: 'product',
      key: 'product_image',
      render: (product) => (
        <img
          src={product.cover_image}
          alt={product.name}
          style={{ width: '80px', height: '80px', objectFit: 'contain' }}
        />
      )
    },
    {
      title: '商品名称',
      dataIndex: 'product',
      key: 'product_name',
      render: (product) => product.name
    },
    {
      title: '单价',
      dataIndex: 'product',
      key: 'price',
      render: (product) => `¥${product.price}`
    },
    {
      title: '数量',
      dataIndex: 'quantity',
      key: 'quantity',
      render: (quantity, record) => (
        <InputNumber
          min={1}
          max={record.product.stock}
          value={quantity}
          onChange={(val) => handleUpdateQuantity(record.id, val)}
        />
      )
    },
    {
      title: '小计',
      dataIndex: 'total_price',
      key: 'total_price',
      render: (price) => `¥${price}`
    },
    {
      title: '操作',
      key: 'action',
      render: (_, record) => (
        <Button
          type="text"
          danger
          icon={<DeleteOutlined />}
          onClick={() => handleDelete(record.id)}
        >
          删除
        </Button>
      )
    }
  ];

  return (
    <div>
      <h2>我的购物车</h2>

      <Space style={{ marginBottom: 16 }}>
        <Button onClick={handleSelectAll} icon={<CheckOutlined />}>全选</Button>
        <Button onClick={handleUnselectAll} icon={<CloseOutlined />}>取消全选</Button>
      </Space>

      <Table
        columns={columns}
        dataSource={cartItems}
        rowKey="id"
        pagination={false}
        footer={() => (
          <div style={{ textAlign: 'right', fontWeight: 'bold', fontSize: '16px' }}>
            选中商品：{summary.selected_items} 件 | 总计：¥{summary.selected_price}
            <Button
              type="primary"
              size="large"
              style={{ marginTop: 16 }}
              onClick={handleCheckout}
            >
              去结算
            </Button>
          </div>
        )}
      />
    </div>
  );
};

export default Cart;