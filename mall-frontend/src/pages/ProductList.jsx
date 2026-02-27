import { Input, Card, Row, Col, Button, Select } from 'antd';
import { SearchOutlined, ShoppingCartOutlined } from '@ant-design/icons';
import { useEffect, useState } from 'react';
import { productApi, cartApi } from '../api';
import { message } from 'antd';
import { useNavigate } from 'react-router-dom';

const ProductList = () => {
  const [products, setProducts] = useState([]);
  const [categories, setCategories] = useState([]);
  const [keyword, setKeyword] = useState('');
  const [categoryId, setCategoryId] = useState('');
  const navigate = useNavigate();

  // 获取商品和分类
  useEffect(() => {
    productApi.getCategories().then(res => setCategories(res));
    fetchProducts();
  }, [categoryId]);

  // 搜索商品
  const fetchProducts = () => {
    const params = {};
    if (categoryId) params.category = categoryId;
    if (keyword) params.keyword = keyword;
    productApi.getProducts(params).then(res => setProducts(res));
  };

  // 添加到购物车
  const addToCart = (product) => {
    cartApi.addCartItem({
      product_id: product.id,
      quantity: 1,
      selected: true
    }).then(() => {
      message.success('添加购物车成功');
    }).catch(() => {
      message.warning('请先登录');
      navigate('/login');
    });
  };

  return (
    <div>
      <h2>商品列表</h2>

      {/* 搜索栏 */}
      <div style={{ marginBottom: 20, display: 'flex', gap: 16 }}>
        <Input
          placeholder="输入商品名称搜索"
          prefix={<SearchOutlined />}
          value={keyword}
          onChange={(e) => setKeyword(e.target.value)}
          onPressEnter={fetchProducts}
          style={{ width: 300 }}
        />
        <Select
          placeholder="选择分类"
          style={{ width: 200 }}
          value={categoryId}
          onChange={(val) => setCategoryId(val)}
        >
          <Select.Option value="">全部分类</Select.Option>
          {categories.map(cat => (
            <Select.Option key={cat.id} value={cat.id}>{cat.name}</Select.Option>
          ))}
        </Select>
        <Button type="primary" onClick={fetchProducts}>搜索</Button>
      </div>

      {/* 商品列表 */}
      <Row gutter={[16, 16]}>
        {products.map(product => (
          <Col xs={12} sm={8} md={6} lg={4} key={product.id}>
            <Card
              hoverable
              cover={<img alt={product.name} src={product.cover_image} style={{ height: '200px', objectFit: 'contain' }} />}
              onClick={() => navigate(`/product/${product.id}`)}
            >
              <Card.Meta
                title={product.name}
                description={
                  <div>
                    <span style={{ color: 'red', fontWeight: 'bold' }}>¥{product.price}</span>
                    {product.original_price && (
                      <span style={{ textDecoration: 'line-through', marginLeft: 8, color: '#999' }}>
                        ¥{product.original_price}
                      </span>
                    )}
                  </div>
                }
              />
              <Button
                type="primary"
                icon={<ShoppingCartOutlined />}
                onClick={(e) => {
                  e.stopPropagation(); // 阻止跳转到商品详情
                  addToCart(product);
                }}
                style={{ marginTop: 8, width: '100%' }}
              >
                加入购物车
              </Button>
            </Card>
          </Col>
        ))}
      </Row>
    </div>
  );
};

export default ProductList;