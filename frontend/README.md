# 408 考研刷题平台 - 前端

Vue 3 + Vite + Element Plus + Pinia。

```bash
npm install
npm run dev      # http://localhost:5173，/api 代理到 http://127.0.0.1:8000
npm run build    # 生产构建，产物在 dist/
```

接口地址在 `src/api/index.js` 里固定为 `/api`，由 Vite 开发代理或 Nginx 转发到后端。
页面与路由见 `src/router/index.js`，状态管理见 `src/stores/`。
