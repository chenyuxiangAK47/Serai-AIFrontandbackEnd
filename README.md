## Serai AI – 后端 + 前端 + 图像实验总览

这是一个为 Serai AI 2.0 准备的**工程练习仓库**，包含：

- **FastAPI 后端**：提供 `GET /health` 和 `POST /generate` 等基础接口。
- **前端 Demo（Vite + React）**：验证前后端是否真正打通。
- **图像生成实验夹 `image-gen-lab`**：用 Replicate + FLUX.1 做生图测试（提示词摸底、成本估算）。

目标是：让新人工程师在**可控范围内**，又能把「前后端打通 + 调大模型 API + 做技术调研」这一整条链路走完。

---

## 1. 项目结构

- `app/`：FastAPI 后端代码
  - `main.py`：应用入口、CORS、中间件、统一异常处理。
  - `api/routes.py`：路由定义（`/health`、`/generate`）。
  - `schemas/generate.py`：`GenerateRequest` / `GenerateResponse` / 错误结构。
  - `services/generator.py`：目前是 **stub 版本**，返回固定的 summary/risks/recommendation，后续可接入 OpenAI / 本地 LLM。
- `serai-frontend-demo/`：前端练习项目（Vite + React + TypeScript）
  - `src/api.ts`：封装调用 `/health` 和 `/generate` 的请求。
  - `src/App.tsx`：简单表单 + 结果展示，用来验证后端联通。
- `image-gen-lab/`：图像生成实验
  - `README.md`：实验说明、环境搭建、成本估算。
  - `requirements.txt`：仅限实验使用的 Python 依赖（不会影响主应用）。
  - `prompts.yaml`：当前使用的 Prompt 集（P1–P6 + 若干变体）。
  - `generate_flux.py`：调用 Replicate 的 FLUX.1 [schnell]/[dev] 批量生图。
  - `outputs/`：本地保存的实验图片（**不会提交到 Git**）。

---

## 2. 快速起后端（FastAPI）

在项目根目录：

```powershell
cd d:\serai-backend
.\.venv\Scripts\activate
uvicorn app.main:app --reload
```

默认会在 `http://127.0.0.1:8000` 启动：

- `GET /health` → `{"status": "ok", "version": "0.1.0"}`
- `POST /generate`
  - 请求体：

    ```json
    { "brand": "Nike", "event": "春季上新", "context": "主打小红书，预算有限" }
    ```

  - 返回体（当前为 stub）：

    ```json
    {
      "summary": "stub summary",
      "risks": ["stub risk 1", "stub risk 2"],
      "recommendation": "stub recommendation"
    }
    ```

> **说明**：  
> - `GenerateResponse` 的字段名就是前端在用的 `summary/risks/recommendation`。  
> - 所有请求都会带上 `X-Request-Id`，异常时会统一返回结构化错误，并打印日志，方便排查。

---

## 3. 快速起前端 Demo（Vite + React）

前端项目在 `serai-frontend-demo/`：

```powershell
cd d:\serai-backend\serai-frontend-demo
npm install        # 首次需要
npm run dev
```

浏览器访问提示地址（一般是 `http://localhost:8080`），页面会：

1. 启动时自动调用 `GET /health`，在顶部显示「后端状态: ok（已连接）」或错误信息。
2. 输入 Brand / Event / Context 后点击「调用 POST /generate」，调用后端，显示 summary / risks / recommendation。

如果后端跑在非默认地址，可以在前端根目录新建 `.env`：

```env
VITE_API_URL=http://127.0.0.1:8000
```

重启 `npm run dev` 后生效。

---

## 4. 图像生成实验（FLUX.1 + Replicate）

详见 `image-gen-lab/README.md`，这里只列关键步骤：

1. **安装依赖**

   ```powershell
   cd d:\serai-backend
   .\.venv\Scripts\activate
   pip install -r image-gen-lab\requirements.txt
   ```

2. **配置 Replicate API Token**

   - 在 `https://replicate.com/account/api-tokens` 创建 token。
   - 复制 `image-gen-lab\.env.example` 为 `.env`，填上：

     ```env
     REPLICATE_API_TOKEN=r8_XXXX...
     ```

3. **使用当前 Prompt 集（P1–P6 + 变体）生成测试图**

   ```powershell
   cd d:\serai-backend\image-gen-lab
   python generate_flux.py --model schnell
   ```

   - 每条 prompt 生成的图会保存在：
     - `image-gen-lab/outputs/flux_schnell/<prompt_id>_schnell_1.png`
   - 当前已经包含：
     - `P1–P6`：Angel 提供的基础 prompt；
     - `P2a/P4a/P5a`：在此基础上做的「弱化 AI 感」变体。

4. **成本基准（基于 2026-02-26 Replicate 公布价格）**

   - FLUX.1 [schnell]：约 **$0.003/张**；
   - FLUX.1 [dev]：约 **$0.030/张**。

   例如：100 用户 × 每人 10 张 / 天：

   - [schnell]：约 **$3 / 天**；
   - [dev]：约 **$30 / 天**。

更多细节已写在 `image-gen-lab/README.md` 中，包括多档用户量下的成本表。

---

## 5. 代码风格 & 错误处理约定（给后面扩展用）

- **后端**
  - 所有新接口尽量沿用：
    - `pydantic` 模型定义请求 / 响应；
    - 统一错误结构：`{"error": {code, message, request_id}}`；
    - 复用 `X-Request-Id` 日志中间件。
  - 如果接第三方 API（OpenAI / Replicate / Vertex 等）：
    - 在 `services/` 下新建对应模块；
    - 统一在这里做 try/except，将外部错误转换成有意义的 `code/message` 返回给前端。

- **前端**
  - 所有请求封装在 `src/api.ts` 里，返回 `Promise<类型>`；
  - 组件里只处理「loading / error / data」三种状态，不直接拼 URL。

- **图像实验**
  - 新的 prompt 一律加在 `prompts.yaml`，尽量带上 `label` 和解释，方便回溯；
  - 输出图片只落在 `outputs/`，不加入 Git 版本控制。

---

## 6. 下一步可以做的事（对照调研任务书）

1. **多模型同 prompt 对比**  
   复用 `prompts.yaml` 里的 P1–P6 和变体，在：
   - OpenAI DALL·E / GPT-4o 原生图像；
   - FLUX.1 [dev]；
   - 后续的 SD3.5 / SDXL  
   上跑同一批 prompt，整理一页「视觉质感 + 成本」对比表。

2. **微调 / LoRA / RAG 路线调研**  
   在确认主力模型（比如 FLUX 或 SD3.5）后，再评估：
   - LoRA 微调 Serai 自有美学的最小数据集规模和成本；
   - 使用 IP-Adapter + 向量检索替代微调的可行性。

3. **把图像生成封到后端 API 里**  
   在 FastAPI 里新增路由（例如 `POST /generate-card-image`），内部调用 `image-gen-lab` 中整理好的模型调用逻辑，让前端 Tarot 卡片可以一键出图。

# Serai 后端技术测试 (FastAPI)

用于支持前端 Demo 运行的后端服务。

## 环境要求
- Python 3.10+

## 本地运行

### 安装与配置
```powershell
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
```

### 启动服务
```powershell
uvicorn app.main:app --reload
```

启动后访问：

* [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)（Swagger 文档）

## 接口说明

### GET /health

健康检查，返回服务状态。

响应示例：

```json
{"status":"ok","version":"0.1.0"}
```

### POST /generate

根据品牌、活动、上下文生成摘要、风险与建议。

请求体示例：

```json
{"brand":"Nike","event":"Launch","context":"Hello"}
```

成功响应示例（当前为 stub）：

```json
{
  "summary":"stub summary",
  "risks":["stub risk 1","stub risk 2"],
  "recommendation":"stub recommendation"
}
```

校验失败示例（例如缺少 `context`）：

```json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "invalid request body",
    "request_id": "..."
  }
}
```

## 设计说明

* 使用 FastAPI + Pydantic 做请求/响应与 schema 校验
* `/generate` 使用内存 TTL 缓存：key = SHA256(brand|event|context)，最多 1000 条、过期时间 10 分钟，避免重复生成、降低延迟与成本
* 分层结构：
  * `app/api` 路由
  * `app/schemas` 请求/响应模型
  * `app/services` 业务逻辑（生成器、缓存）
  * `app/core` 配置（环境变量）
* 请求 ID 中间件：自动生成或透传 `X-Request-Id`，并在响应中返回，便于排查
* 统一错误响应格式（含 code、message、request_id）

## 配置项

环境变量说明见 `.env.example`：

* `GENERATOR_MODE`：`mock` | `llm`，当前默认 mock
* `LLM_API_KEY`：仅在 `llm` 模式下需要，不在代码中硬编码

## 若有更多时间会做的改进

* 接入真实 LLM 客户端，并加上超时、重试、熔断
* 缓存可扩展为 Redis 或分布式方案
* 增加限流与请求体大小限制
* 补充更多测试用例（pytest）与覆盖率
* 基于样本数据做简单 RAG（分块、向量检索、pgvector），并做效果与成本评估
