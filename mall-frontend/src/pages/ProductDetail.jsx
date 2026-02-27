import { Card, Button, Descriptions, Image, Row, Col, InputNumber, message } from 'antd';
import { ShoppingCartOutlined } from '@ant-design/icons';
import { useEffect, useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { productApi, cartApi } from '../api';

const ProductDetail = () => {
  const { id } = useParams();
  const [product, setProduct] = useState(null);
  const [quantity, setQuantity] = useState(1);
  const navigate = useNavigate();

  // 获取商品详情
  useEffect(() => {
    productApi.getProducts({ id }).then(res => {
      if (res.length > 0) setProduct(res[0]);
    });
  }, [id]);

  if (!product) return <div>加载中...</div>;

  // 添加到购物车
  const addToCart = () => {
    cartApi.addCartItem({
      product_id: product.id,
      quantity,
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
      <h2>{product.name}</h2>
      <Row gutter={[24, 24]}>
        {/* 商品图片 */}
        <Col xs={24} md={8}>
          <Image
            width="100%"
            src={product.cover_image}
            fallback="https://via.placeholder.com/400x400?text=暂无图片"
          />
        </Col>

        {/* 商品信息 */}
        <Col xs={24} md={16}>
          <Card>
            <Descriptions column={1} size="large">
              <Descriptions.Item label="价格">
                <span style={{ color: 'red', fontSize: '24px', fontWeight: 'bold' }}>¥{product.price}</span>
                {product.original_price && (
                  <span style={{ textDecoration: 'line-through', marginLeft: 16, color: '#999' }}>
                    ¥{product.original_price}
                  </span>
                )}
              </Descriptions.Item>
              <Descriptions.Item label="库存">{product.stock} 件</Descriptions.Item>
              <Descriptions.Item label="分类">{product.category?.name}</Descriptions.Item>
              <Descriptions.Item label="描述">{product.description || '暂无描述'}</Descriptions.Item>
            </Descriptions>

            <div style={{ marginTop: 24, display: 'flex', alignItems: 'center', gap: 16 }}>
              <span>数量：</span>
              <InputNumber
                min={1}
                max={product.stock}
                value={quantity}
                onChange={setQuantity}
              />
              <Button
                type="primary"
                size="large"
                icon={<ShoppingCartOutlined />}
                onClick={addToCart}
              >
                加入购物车
              </Button>
            </div>
          </Card>
        </Col>
      </Row>
    </div>
  );
};

export default ProductDetail;