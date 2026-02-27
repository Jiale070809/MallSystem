import React from 'react';
import ReactDOM from 'react-dom/client';
import { RouterProvider } from 'react-router-dom';
import router from './router';
import 'antd/dist/reset.css'; // antd 样式（确保 antd 版本 >= 5.x）

// 删除 import './index.css'（因为没有这个文件，不需要）

const root = ReactDOM.createRoot(document.getElementById('root'));
root.render(
  <React.StrictMode>
    <RouterProvider router={router} />
  </React.StrictMode>
);