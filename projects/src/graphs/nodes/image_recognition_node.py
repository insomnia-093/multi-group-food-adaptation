import json
import os

from coze_coding_dev_sdk import LLMClient
from coze_coding_utils.runtime_ctx.context import Context
from graphs.state import ImageRecognitionInput, ImageRecognitionOutput
from langchain_core.messages import HumanMessage
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime


def image_recognition_node(state: ImageRecognitionInput, config: RunnableConfig, runtime: Runtime[Context]) -> ImageRecognitionOutput:
    """
    title: 菜品图片识别
    desc: 使用多模态大模型识别菜品图片，提取菜品名称、食材、营养数据、过敏原和配料表文字
    integrations: 大语言模型
    """
    ctx = runtime.context
    
    # 从配置文件读取模型配置
    cfg_file = os.path.join(os.getenv("COZE_WORKSPACE_PATH"), config['metadata']['llm_cfg'])
    with open(cfg_file, 'r', encoding='utf-8') as fd:
        _cfg = json.load(fd)
    
    llm_config = _cfg.get("config", {})
    model = llm_config.get("model", "doubao-seed-1-6-vision-250815")
    temperature = llm_config.get("temperature", 0.3)
    max_completion_tokens = llm_config.get("max_completion_tokens", 4096)
    
    # 初始化LLM客户端
    client = LLMClient(ctx=ctx)
    
    # 构建多模态消息（文本 + 图片）
    messages = [
        HumanMessage(content=[
            {
                "type": "text",
                "text": "请识别这张菜品图片，并提取以下信息：\n1. 菜品名称\n2. 主要食材列表（按重要性排序）\n3. 营养数据估算（每100g的热量、蛋白质、脂肪、碳水化合物，单位分别为kcal/g）\n4. 可能的过敏原（如花生、牛奶、麸质、鸡蛋等）\n5. 配料表文字描述\n\n请以JSON格式返回，格式如下：\n{\n  \"dish_name\": \"菜品名称\",\n  \"ingredients\": [\"食材1\", \"食材2\"],\n  \"nutrition\": {\n    \"calories_per_100g\": 数值,\n    \"protein_per_100g\": 数值,\n    \"fat_per_100g\": 数值,\n    \"carbs_per_100g\": 数值\n  },\n  \"allergens\": [\"过敏原1\", \"过敏原2\"],\n  \"ingredient_text\": \"配料表描述\"\n}"
            },
            {
                "type": "image_url",
                "image_url": {"url": state.dish_image.url}
            }
        ])
    ]
    
    # 调用模型
    response = client.invoke(
        messages=messages,
        model=model,
        temperature=temperature,
        max_completion_tokens=max_completion_tokens
    )
    
    # 安全处理响应内容
    def get_text_content(content):
        if isinstance(content, str):
            return content
        elif isinstance(content, list):
            if content and isinstance(content[0], str):
                return " ".join(content)
            else:
                text_parts = []
                for item in content:
                    if isinstance(item, dict) and item.get("type") == "text":
                        text_parts.append(item.get("text", ""))
                return " ".join(text_parts)
        return str(content)
    
    response_text = get_text_content(response.content)
    
    # 解析JSON响应
    try:
        result = json.loads(response_text)
        dish_name = result.get("dish_name", "")
        ingredients = result.get("ingredients", [])
        nutrition = result.get("nutrition", {})
        allergens = result.get("allergens", [])
        ingredient_text = result.get("ingredient_text", "")
    except json.JSONDecodeError:
        # 如果JSON解析失败，提供默认值
        dish_name = "未知菜品"
        ingredients = []
        nutrition = {}
        allergens = []
        ingredient_text = response_text
    
    return ImageRecognitionOutput(
        dish_name=dish_name,
        ingredients=ingredients,
        nutrition=nutrition,
        allergens=allergens,
        ingredient_text=ingredient_text
    )
