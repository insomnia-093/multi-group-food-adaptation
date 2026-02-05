## 项目概述
- **名称**: 多群体适配的菜品图像解析系统
- **功能**: 通过图片识别菜品，针对老年人、孕妇、健身人群、幼儿家长等不同群体提供个性化的饮食建议和适配内容

### 节点清单
| 节点名 | 文件位置 | 类型 | 功能描述 | 分支逻辑 | 配置文件 |
|-------|---------|------|---------|---------|---------|
| image_recognition | `graphs/nodes/image_recognition_node.py` | agent | 使用多模态大模型识别菜品图片，提取菜品名称、食材、营养数据、过敏原和配料表文字 | - | `config/image_recognition_cfg.json` |
| route_by_user_group | `graphs/graph.py` | condition | 根据用户群体（老年人、孕妇、健身人群、幼儿家长）分流到对应的适配节点 | "老年人"→elderly_adapter, "孕妇"→pregnant_adapter, "健身人群"→fitness_adapter, "幼儿家长"→child_adapter | - |
| elderly_adapter | `graphs/nodes/elderly_adapter_node.py` | agent | 为老年人群体生成适配内容，包括放大的配料表和语音播报文本 | - | `config/elderly_adapter_cfg.json` |
| pregnant_adapter | `graphs/nodes/pregnant_adapter_node.py` | agent | 为孕妇群体生成适配内容，高亮孕期禁忌食材，提供风险提示和安全替代建议 | - | `config/pregnant_adapter_cfg.json` |
| fitness_adapter | `graphs/nodes/fitness_adapter_node.py` | agent | 为健身人群生成适配内容，详细展示营养数据，标注适合增肌/减脂，提供搭配建议 | - | `config/fitness_adapter_cfg.json` |
| child_adapter | `graphs/nodes/child_adapter_node.py` | agent | 为幼儿家长群体生成适配内容，突出过敏原，提供儿童友好度评分，标注是否适合不同年龄段 | - | `config/child_adapter_cfg.json` |
| merge_output | `graphs/nodes/merge_output_node.py` | task | 将各分支结果整合成结构化JSON，包含基础信息、专属内容和适配建议 | - | - |

**类型说明**: task(task节点) / agent(大模型) / condition(条件分支) / looparray(列表循环) / loopcond(条件循环)

## 子图清单
| 子图名 | 文件位置 | 功能描述 | 被调用节点 |
|-------|---------|------|---------|-----------|

## 集成使用
- 图片识别节点使用集成：大语言模型（多模态vision模型）
- 老年适配节点使用集成：大语言模型
- 孕妇适配节点使用集成：大语言模型
- 健身适配节点使用集成：大语言模型
- 幼儿适配节点使用集成：大语言模型

## 工作流流程
1. 用户上传菜品图片，选择用户群体
2. 图片识别节点：使用多模态大模型识别菜品，提取菜品信息
3. 条件分流：根据用户群体选择对应的适配节点
4. 群体适配节点：生成针对该群体的个性化内容
5. 整合输出：将所有信息整合成结构化JSON返回

## 使用示例
### 老年人群体
输入：
- 菜品图片：清炒时蔬
- 用户群体：老年人

输出：
- 基础信息：菜品名称、食材、营养数据
- 老年群体适配：放大的配料表、语音播报文本、健康建议

### 孕妇群体
输入：
- 菜品图片：薏米排骨汤
- 用户群体：孕妇

输出：
- 基础信息：菜品名称、食材、过敏原
- 孕妇群体适配：风险提示、禁忌食材高亮、替代建议

### 健身人群
输入：
- 菜品图片：香煎鸡胸肉
- 用户群体：健身人群

输出：
- 基础信息：菜品名称、食材、营养数据
- 健身群体适配：营养数据、增肌/减脂标注、搭配建议

### 幼儿家长
输入：
- 菜品图片：番茄意面
- 用户群体：幼儿家长

输出：
- 基础信息：菜品名称、食材、过敏原
- 幼儿群体适配：过敏原提示、儿童友好度评分、适合年龄段
