# 前后端打通步骤（Serai 笔试 Demo）

目标：让**现有前端 Demo** 能连上**本仓库的 FastAPI 后端**（`/health`、`/generate`），并正常跑通。

---

## 1. 前端在哪

- 前端已放在：**`d:\serai-backend\serai-frontend-demo`**
- 来源：你从 `D:\Myfile\serai-backend-test-main` 拷过来的那份；里面**缺少 `src` 目录**，所以已经在本仓库里补了一个**最小可运行版本**，专门用来调后端的 `/health` 和 `/generate`。

---

## 2. 后端在哪、怎么起

- 后端就是本仓库根目录的 **FastAPI 应用**（`app/`）。
- 在项目根目录执行：

```powershell
cd d:\serai-backend
.\.venv\Scripts\activate
uvicorn app.main:app --reload
```

- 服务会在 **http://127.0.0.1:8000** 启动。
- 可先打开 http://127.0.0.1:8000/docs 确认 `/health` 和 `POST /generate` 能调通。

---

## 3. 前端怎么起、连到后端

- 前端默认会请求 **http://localhost:8000**（和上面后端一致）。
- 在**另一个终端**里执行：

```powershell
cd d:\serai-backend\serai-frontend-demo
npm install
npm run dev
```

- 浏览器打开终端里提示的地址（一般是 **http://localhost:8080**）。
- 页面会：
  1. 自动请求 `GET /health`，显示「后端状态: ok（已连接）」或报错；
  2. 填写 Brand / Event / Context 后点「调用 POST /generate」，把返回的 summary / risks / recommendation 显示在下面。

如果后端跑在别的地址或端口，在前端目录下新建 `.env`，写：

```env
VITE_API_URL=http://你的后端地址:端口
```

然后重启 `npm run dev`。

---

## 4. 接口约定（和当前后端一致）

- **GET /health**  
  返回：`{ "status": "ok", "version": "0.1.0" }`

- **POST /generate**  
  - 请求体：`{ "brand": " string ", "event": " string ", "context": " string " }`  
  - 成功响应：`{ "summary": "...", "risks": ["...", "..."], "recommendation": "..." }`  
  - 校验失败：400，body 里带 `error.code`、`error.message` 等。

前端 `serai-frontend-demo` 里的表单和展示就是按这个约定写的。

---

## 5. 小结

| 步骤 | 操作 |
|------|------|
| 1 | 启动后端：`cd d:\serai-backend` → 激活 venv → `uvicorn app.main:app --reload` |
| 2 | 启动前端：`cd d:\serai-backend\serai-frontend-demo` → `npm install` → `npm run dev` |
| 3 | 浏览器打开前端地址（如 http://localhost:8080），看是否显示「后端已连接」，再试一次 POST /generate |

这样就把「笔试要求的前后端连上、让 demo 运转起来」做完了。若你之后拿到完整版前端源码（带完整 `src`），可以替换 `serai-frontend-demo` 里的内容，只要保证请求的仍是 `GET /health` 和 `POST /generate`，并设置好 `VITE_API_URL` 即可。
