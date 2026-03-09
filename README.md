# Crypto Hourly X Publisher

每小时自动生成并发布加密货币行情分析推文到 X (Twitter) 的 Python 系统。

## 功能概述

- 每小时执行一次（可配置整点后第 N 分钟）
- 从 **API A**（市场价格与特征日志）和 **API B**（订单簿特征）拉取过去 1 小时数据
- 解析、对齐后生成结构化摘要，再经 ChatGPT 生成市场分析与推文文案
- 生成 1600x900 深色数据图卡 PNG
- 将「文字 + 图片」发布到 X，并做同窗口防重复发布

## 技术栈

- Python 3.11+
- httpx / pydantic / openai / Pillow / tweepy / APScheduler / tenacity / loguru

## 安装

### 1. 创建并激活虚拟环境

```bash
cd crypto_hourly_publisher
python3 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

日常开发时，每次进入项目目录后执行 `source .venv/bin/activate` 即可使用该环境。

### 2. 可选：千问 (Qwen) 大模型 + GPU

若后续希望在本环境中使用千问等本地大模型并利用 GPU，可安装可选依赖（需先安装支持 CUDA 的 PyTorch）：

```bash
# 1) 按 CUDA 版本安装 PyTorch（见 https://pytorch.org/get-started/locally/）
# 例如 CUDA 12.1:
# pip install torch --index-url https://download.pytorch.org/whl/cu121

# 2) 安装千问/推理相关依赖
pip install -r requirements-gpu.txt
```

当前项目默认使用 OpenAI API；接入千问时只需在 `app/clients/` 中增加兼容接口或切换 `OPENAI_MODEL` 的调用实现即可，虚拟环境已预留兼容性。

## 环境变量

复制 `.env.example` 为 `.env` 并填写：

```bash
cp .env.example .env
```

主要变量：

| 变量 | 说明 |
|------|------|
| `OPENAI_API_KEY` | OpenAI API 密钥 |
| `OPENAI_MODEL` | 模型，如 gpt-4o-mini |
| `MARKET_API_BASE_URL` | API A 基地址 |
| `ORDERBOOK_API_BASE_URL` | API B 基地址 |
| `SYMBOLS` | 币种列表，逗号分隔，如 BTCUSDT,ETHUSDT,SOLUSDT |
| `POST_MINUTE_OFFSET` | 每小时第几分钟执行，如 3 表示 xx:03 |
| `OUTPUT_DIR` | 输出目录（图片、posted_store.json） |
| `DRY_RUN` | true 时不真实发推，仅打日志 |
| `USE_MOCK_DATA` | true 时使用内置 mock 数据，不请求真实 API A/B |
| X 相关 | `X_API_KEY`, `X_API_SECRET`, `X_ACCESS_TOKEN`, `X_ACCESS_TOKEN_SECRET`, `X_BEARER_TOKEN` |

## 本地运行

### 单次运行（推荐先用于 mock 验证）

```bash
python run.py
```

默认行为：加载 `.env`，执行**一次**整点小时窗口的 pipeline（拉数据 → 摘要 → 分析 → 出图 → 发布）。  
当 `USE_MOCK_DATA=true` 且 `DRY_RUN=true` 时，不请求真实 API，不发真实推文，可完整跑通并写入 `posted_store`。

### 定时调度

```bash
RUN_SCHEDULER=1 python run.py
```

将按 `POST_MINUTE_OFFSET` 在每小时第 N 分钟执行一次 pipeline。

## Mock 模式说明

- `USE_MOCK_DATA=true`：不请求 API A/B，使用内置的 mock 市场日志行和 mock 订单簿记录；时间窗口与「当前整点 −1 小时」对齐。
- `DRY_RUN=true`：X 客户端不上传媒体、不发推，仅打日志并返回模拟的 `tweet_id`。
- 二者同时开启时，执行 `python run.py` 可完成：mock 数据 → 解析 → 对齐 → 摘要 → mock 分析 → 真实生成 PNG → 模拟发布 → 写入 `posted_store`。

## 真实 API 接入

- **API A**：`GET {MARKET_API_BASE_URL}/api/log?file={symbol}.log&n={N}`，返回 JSON 含 `lines`（日志行数组）。解析见 `app/parsers/market_log_parser.py`。
- **API B**：`GET {ORDERBOOK_API_BASE_URL}/history?symbol={symbol}&window=1h&n={N}`，返回 JSON 含 `data`（订单簿特征数组）。模型见 `app/models/orderbook_models.py`。
- 将 `USE_MOCK_DATA` 设为 `false`、填写真实 API 与 X 凭证后即可接入生产。

## API A 日志格式解析

- 每行以 `[M30]`、`[H1]` 等 timeframe 开头，当前仅解析 `[H1]`。
- 格式为 `key=value`，空格分隔；`reasons=['a','b']` 为列表需单独解析。
- `bar_ts`、`tokyo_now` 解析为带时区的 datetime；数值字段解析为 float/int。
- 详见 `app/parsers/market_log_parser.py` 中的 `parse_market_log_line`、`find_h1_bar_for_window`。

## API B 订单簿字段说明

- `data` 中每项对应一个时间窗口（如 1h）的聚合特征。
- 常用字段：`bar_ts`、`ob_last_mid_last`、`ob_last_mid_ret_bps`、`ob_last_imb_200_mean`、`ob_last_wimb_200_mean`、`ob_last_liq20_net`、`ob_last_wall_net_200_mean`、`lvl_res_wall`、`lvl_sup_wall` 等。
- 完整模型见 `app/models/orderbook_models.py`。

## 项目结构

```
app/
  config.py          # 配置
  logger.py          # 日志
  scheduler.py       # 定时任务
  main.py            # 调度入口
  clients/          # API 与 X 客户端
  parsers/          # 市场日志解析
  models/           # Pydantic 模型
  services/         # 拉取、摘要、分析、出图、发布、流水线
  prompts/          # LLM 提示词
  utils/             # 时间、重试、文本
  storage/           # posted_store 防重复
run.py              # 单次/调度入口
tests/              # pytest 测试
```

## 测试

```bash
pytest tests/ -v
```

## 扩展预留

- 按币种不同 prompt、多语言/双语推文、线程推文、分析结果落盘 JSON、失败告警、多账号、历史窗口回放等，在设计与配置上已预留扩展点，可在后续迭代中实现。
