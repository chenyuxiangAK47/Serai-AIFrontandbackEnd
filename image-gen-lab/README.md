## Serai 图像生成实验（FLUX / Replicate）

**目标**：在一个独立的 `image-gen-lab` 实验夹里，先把 **Replicate + FLUX.1** 跑通，完成：

- **环境搭建**：本地脚本能调用 Replicate 的 FLUX.1 [schnell]/[dev] 生成图片。
- **Prompt 质量摸底**：用 Angel 提供的 **P1–P6** prompt 批量出图，图片文件落盘，方便截图回传。
- **成本估算**：基于 Replicate 当前单价，计算 100 / 1,000 / 10,000 用户、每天 10 张图的成本。

---

## 1. 文件结构

- `image-gen-lab/README.md`：本说明。
- `image-gen-lab/requirements.txt`：本实验所需 Python 依赖。
- `image-gen-lab/.env.example`：Replicate API key 示例配置。
- `image-gen-lab/prompts.yaml`：P1–P6 的英文 prompt 文本和标签。
- `image-gen-lab/generate_flux.py`：调用 FLUX.1 [schnell]/[dev] 生成图片的脚本。
- （运行后）`image-gen-lab/outputs/`：保存生成图片，方便直接截图给 Angel。

---

## 2. 一次性环境准备

在 `d:\serai-backend` 根目录里：

```powershell
cd d:\serai-backend
.\.venv\Scripts\activate  # 如果已经有 venv，直接复用
pip install -r image-gen-lab\requirements.txt
```

然后配置 Replicate API：

1. 在浏览器打开 `https://replicate.com/account/api-tokens`，注册 / 登录，创建一个 API token。
2. 复制 `image-gen-lab\.env.example` 为 `.env`，填入你的 token：

```env
REPLICATE_API_TOKEN=r8_XXXXXXXXXXXXXXXX
```

---

## 3. 生成测试图片（P1–P6）

推荐在实验夹下执行脚本：

```powershell
cd d:\serai-backend\image-gen-lab
python generate_flux.py --model schnell
```

- 默认会读取当前目录下的 `prompts.yaml`。
- 对每个 prompt（P1–P6）各生成 **1 张图**。
- 图片会保存在 `outputs/flux_schnell/` 下，文件名类似：
  - `p1_schnell_1.png`
  - `p2_schnell_1.png`
  - ...

如果要用 FLUX.1 [dev] 对比质量和成本：

```powershell
python generate_flux.py --model dev
```

图片会保存在 `outputs/flux_dev/`。

生成完成后，把 `outputs/...` 里的图片直接截图发给 Angel 即可（无需做二次处理）。

---

## 4. Prompt 集（P1–P6）

所有 prompt 已写入 `prompts.yaml`，结构类似：

```yaml
P1:
  label: "植物/花卉，接近参考图"
  prompt: "A single cymbidium orchid on pure white background, ..."
```

如果后续要新增 prompt，只需要在 `prompts.yaml` 里继续加 `P7`, `P8` 等条目，脚本会自动读取。

---

## 5. 成本估算（基于 2026-02-26 Replicate 定价）

> 数据来源：Replicate / 公开价格对比站，单位均为 **美元**，按 **1024×1024** 标准输出来估算。

当前大致单价：

- **FLUX.1 [schnell]**：约 **$0.003 / 张**
- **FLUX.1 [dev]**：约 **$0.030 / 张**

假设：每个用户每天生成 **10 张卡片**。

| 模型              | 用户数 | 每日图片量 | 单价（$/张） | 预估每日成本 |
|-------------------|--------|------------|--------------|--------------|
| FLUX.1 [schnell] | 100    | 1,000      | 0.003        | ≈ **$3 / 天**   |
| FLUX.1 [schnell] | 1,000  | 10,000     | 0.003        | ≈ **$30 / 天**  |
| FLUX.1 [schnell] | 10,000 | 100,000    | 0.003        | ≈ **$300 / 天** |
| FLUX.1 [dev]     | 100    | 1,000      | 0.030        | ≈ **$30 / 天**  |
| FLUX.1 [dev]     | 1,000  | 10,000     | 0.030        | ≈ **$300 / 天** |
| FLUX.1 [dev]     | 10,000 | 100,000    | 0.030        | ≈ **$3,000 / 天** |

**直观结论**：

- **[schnell] 非常便宜**，适合 MVP 和 prompt 摸底阶段大规模试图。
- **[dev] 更贵一个数量级**，适合少量高质量对比测试，或未来付费功能的 “高画质档位”。

---

## 6. 接下来可以做什么？

- **今天（MVP）**：先用 `python generate_flux.py --model schnell` 跑出 P1–P6，每个 1 张，截图发给 Angel 选方向。
- **今晚/本周内**：
  - 复用同一脚本，用 [dev] 再生成一轮小样，对比质感与色彩控制。
  - 根据 Angel 的反馈，在 `prompts.yaml` 里微调关键词（如 `editorial`, `botanical`, `muted palette` 等），做 5–10 组变体。
- **下一步**（在单独文档里展开）：把 “单次调用脚本” 抽成 FastAPI 后端的一个 `/generate-card-image` 路由，前端 Tarot 卡片点击即可触发生成 / 拉取。

