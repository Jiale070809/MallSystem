import { Carousel, Card, Row, Col, Button } from 'antd';
import { ShoppingCartOutlined } from '@ant-design/icons';
import { useEffect, useState } from 'react';
import { productApi, cartApi } from '../api';
import { useNavigate } from 'react-router-dom';
import { message } from 'antd';

const Home = () => {
  const [banners, setBanners] = useState([]);
  const [hotProducts, setHotProducts] = useState([]);
  const navigate = useNavigate();

  // 获取轮播图和热门商品
  useEffect(() => {
    productApi.getBanners().then(res => setBanners(res));
    productApi.getHotProducts().then(res => setHotProducts(res));
  }, []);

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
      {/* 轮播图 */}
      <Carousel autoplay style={{ marginBottom: 20 }}>
        {banners.map(item => (
          <div key={item.id}>
            <img
              src={item.image}
              alt={item.title}
              style={{ width: '100%', height: '400px', objectFit: 'cover' }}
            />
          </div>
        ))}
      </Carousel>

      {/* 热门商品 */}
      <h2>热门商品</h2>
      <Row gutter={[16, 16]}>
        {hotProducts.map(product => (
          <Col xs={12} sm={8} md={6} lg={4} key={product.id}>
            <Card
              hoverable
              cover={<img alt={product.name} src={product.cover_image} style={{ height: '200px', objectFit: 'contain' }} />}
              actions={[
                <Button
                  type="primary"
                  icon={<ShoppingCartOutlined />}
                  onClick={() => addToCart(product)}
                >
                  加入购物车
                </Button>
              ]}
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
            </Card>
          </Col>
        ))}
      </Row>
    </div>
  );
};

export default Home;