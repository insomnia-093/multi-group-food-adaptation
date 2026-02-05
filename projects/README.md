# 多群体适配菜品图像解析系统

## 项目简介

这是一个基于 **LangChain + LangGraph** 构建的智能菜品分析系统，通过多模态AI模型识别菜品图片，为不同用户群体（老年人、孕妇、健身人群、幼儿家长）生成个性化的饮食建议和适配内容。

## 核心功能

- 🖼️ **菜品识别**：使用多模态视觉模型识别菜品，提取菜品名称、食材、营养数据、过敏原等信息
- 👵 **老年人适配**：放大配料表、提供语音播报文本、健康建议
- 🤰 **孕妇群体适配**：识别禁忌食材、提供风险提示和替代建议
- 💪 **健身人群适配**：详细营养数据展示、增肌/减脂标注、搭配建议
- 👧 **幼儿家长适配**：过敏原提示、儿童友好度评分、年龄段推荐

## 项目架构

```
项目工作流程：
图片输入 → 菜品识别 → 用户分流 → 群体适配 → 结果整合 → JSON输出
         (image_recognition) ↓  (route_by_user_group)
                    ├→ elderly_adapter
                    ├→ pregnant_adapter
                    ├→ fitness_adapter
                    └→ child_adapter
                              ↓
                        merge_output
```

## 目录结构

```
src/
├── main.py                 # 主程序入口（CLI + FastAPI服务）
├── agents/                 # 代理定义
├── graphs/                 # 工作流图定义
│   ├── graph.py           # 主工作流图（节点定义、路由逻辑）
│   ├── state.py           # 状态定义（GraphInput、GlobalState等）
│   └── nodes/             # 各功能节点
│       ├── image_recognition_node.py
│       ├── elderly_adapter_node.py
│       ├── pregnant_adapter_node.py
│       ├── fitness_adapter_node.py
│       ├── child_adapter_node.py
│       └── merge_output_node.py
├── storage/               # 存储层
│   ├── database/         # 数据库（SQLAlchemy）
│   ├── memory/           # 会话内存管理
│   └── s3/               # S3对象存储
├── utils/                # 工具库
│   ├── openai/          # OpenAI API集成
│   ├── log/             # 日志系统
│   ├── helper/          # 辅助函数
│   ├── error/           # 错误分类与处理
│   ├── messages/        # 消息格式定义
│   ├── runnable/        # LangChain Runnable包装
│   └── file/            # 文件操作
├── tools/                # 工具函数集合
└── __init__.py

config/                    # LLM配置文件
├── image_recognition_cfg.json
├── elderly_adapter_cfg.json
├── pregnant_adapter_cfg.json
├── fitness_adapter_cfg.json
└── child_adapter_cfg.json
```

## 核心节点说明

| 节点 | 功能 | 输入 | 输出 | LLM配置 |
|------|------|------|------|--------|
| **image_recognition** | 菜品识别 | 图片 + 用户群体 | 菜品名、食材、营养、过敏原 | image_recognition_cfg.json |
| **elderly_adapter** | 老年人适配 | 菜品信息 | 放大配料表、语音文本 | elderly_adapter_cfg.json |
| **pregnant_adapter** | 孕妇适配 | 菜品信息 | 风险提示、禁忌食材 | pregnant_adapter_cfg.json |
| **fitness_adapter** | 健身人群适配 | 菜品信息 | 营养分析、增肌/减脂建议 | fitness_adapter_cfg.json |
| **child_adapter** | 幼儿家长适配 | 菜品信息 | 过敏原、友好度评分、年龄推荐 | child_adapter_cfg.json |
| **merge_output** | 结果合并 | 所有适配数据 | 结构化JSON输出 | 无 |

## 快速开始

### 前置要求

- Python 3.10+
- OpenAI API密钥（用于LLM调用）
- pip / conda 包管理器

### 安装依赖

```bash
# 方式1：使用setup脚本
bash scripts/setup.sh

# 方式2：手动安装
pip install -r requirements.txt
```

### 配置环境变量

创建 `.env` 文件或配置系统环境变量：

```bash
# OpenAI API配置
OPENAI_API_KEY=your_api_key_here
OPENAI_API_BASE=https://api.openai.com/v1  # 可选，自定义API endpoint

# 数据库配置（可选）
DB_HOST=localhost
DB_PORT=5432
DB_NAME=food_analysis

# S3存储配置（可选）
AWS_ACCESS_KEY_ID=your_access_key
AWS_SECRET_ACCESS_KEY=your_secret_key
AWS_S3_BUCKET=your_bucket_name
```

### 本地运行

#### 1. 运行完整工作流

```bash
bash scripts/local_run.sh -m flow
```

输入示例：
```json
{
    "image_path": "path/to/food_image.jpg",
    "user_group": "老年人"
}
```

#### 2. 运行单个节点（调试）

```bash
bash scripts/local_run.sh -m node -n image_recognition
bash scripts/local_run.sh -m node -n elderly_adapter
```

#### 3. 启动HTTP服务

```bash
bash scripts/http_run.sh -m http -p 5000
```

服务启动后，可通过以下方式调用：

```bash
# 分析菜品（POST /analyze）
curl -X POST http://localhost:5000/analyze \
  -H "Content-Type: application/json" \
  -d '{
    "image_path": "path/to/food_image.jpg",
    "user_group": "孕妇"
  }'

# 流式输出
curl -X POST http://localhost:5000/analyze/stream \
  -H "Content-Type: application/json" \
  -d '{
    "image_path": "path/to/food_image.jpg",
    "user_group": "健身人群"
  }'
```

## API 接口

### 请求格式

```json
{
    "image_path": "string",     // 菜品图片路径
    "user_group": "string",     // 用户群体：老年人|孕妇|健身人群|幼儿家长
    "session_id": "string"      // 可选，会话ID用于追踪
}
```

### 响应格式

```json
{
    "code": 0,
    "message": "success",
    "data": {
        "dish_name": "清炒时蔬",
        "ingredients": ["油菜", "胡萝卜", "盐"],
        "nutritional_info": {
            "calories": 150,
            "protein": 5,
            "fat": 8,
            "carbs": 15
        },
        "allergens": ["大豆"],
        "elderly_adaptation": {
            "enlarged_ingredients": "放大版配料表...",
            "voice_text": "语音播报文本..."
        },
        // 其他群体的适配内容...
        "merge_output": {
            "basic_info": {...},
            "group_adaptation": {...}
        }
    }
}
```

## 配置管理

LLM参数配置存储在 `config/` 目录下的JSON文件中：

```json
{
    "model": "gpt-4-vision",
    "temperature": 0.7,
    "max_tokens": 2000,
    "system_prompt": "You are a food analysis expert...",
    "timeout": 30
}
```

修改配置后无需重启服务，系统会自动重新加载。

## 日志与调试

### 查看日志

```bash
# 实时查看日志
tail -f logs/app.log

# 查看特定日期的日志
tail -f logs/app.2024-01-15.log
```

### 启用调试模式

在 `src/utils/log/config.py` 中调整：

```python
LOG_LEVEL = "DEBUG"  # 改为 DEBUG 获取详细日志
```

### 查看工作流执行流程

系统会自动生成工作流追踪日志，包含：
- 各节点执行耗时
- LLM调用次数和token消耗
- 错误堆栈追踪

## 测试

### 运行单元测试

```bash
# 测试菜品识别节点
python test_merge_node.py

# 测试完整工作流
python test_workflow.py
```

### 测试示例

```python
from src.graphs.graph import main_graph
from src.graphs.state import GraphInput

# 创建测试输入
test_input = GraphInput(
    image_path="test_images/pizza.jpg",
    user_group="健身人群"
)

# 运行工作流
result = main_graph.invoke(test_input)
print(result)
```

## 性能优化

### 缓存策略

- 菜品识别结果会缓存到内存或数据库中
- 相同图片的识别结果可快速复用

### 流式处理

启用流式输出可减少客户端等待时间：

```python
# 生成式迭代调用
for chunk in main_graph.stream(test_input):
    print(chunk)
```

## 故障排查

### 常见问题

| 问题 | 解决方案 |
|------|--------|
| OpenAI API超时 | 检查网络连接，增加超时时间配置 |
| 菜品识别不准确 | 检查图片质量，调整vision模型配置 |
| 内存不足 | 使用S3存储替代本地存储 |
| 数据库连接失败 | 检查数据库服务状态和连接配置 |

### 获取技术支持

查看详细的工作流文档：[AGENTS.md](AGENTS.md)

## 贡献指南

欢迎提交Issue和Pull Request来改进项目。

## 许可证

MIT License

## 更新日志

### v1.0.0 (2026-02-05)
- ✅ 实现菜品识别功能
- ✅ 支持4种用户群体适配
- ✅ 完成HTTP服务接口
- ✅ 集成错误分类和日志系统

