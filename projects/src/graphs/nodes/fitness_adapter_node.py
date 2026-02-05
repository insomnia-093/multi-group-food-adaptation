import json
import os

from coze_coding_dev_sdk import LLMClient
from coze_coding_utils.runtime_ctx.context import Context
from graphs.state import FitnessAdapterInput, FitnessAdapterOutput
from jinja2 import Template
from langchain_core.messages import SystemMessage, HumanMessage
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime


def fitness_adapter_node(state: FitnessAdapterInput, config: RunnableConfig, runtime: Runtime[Context]) -> FitnessAdapterOutput:
    """
    title: 健身人群适配
    desc: 为健身人群生成适配内容，详细展示营养数据，标注适合增肌/减脂，提供搭配建议
    integrations: 大语言模型
    """
    ctx = runtime.context
    
    # 从配置文件读取模型配置
    cfg_file = os.path.join(os.getenv("COZE_WORKSPACE_PATH"), config['metadata']['llm_cfg'])
    with open(cfg_file, 'r', encoding='utf-8') as fd:
        _cfg = json.load(fd)
    
    llm_config = _cfg.get("config", {})
    model = llm_config.get("model", "doubao-seed-1-8-251228")
    temperature = llm_config.get("temperature", 0.6)
    max_completion_tokens = llm_config.get("max_completion_tokens", 2048)
    
    sp = _cfg.get("sp", "")
    up = _cfg.get("up", "")
    
    # 使用jinja2模板渲染用户提示词
    up_tpl = Template(up)
    user_prompt_content = up_tpl.render({
        "dish_name": state.dish_name,
        "ingredients": ", ".join(state.ingredients),
        "nutrition": state.nutrition
    })
    
    # 初始化LLM客户端
    client = LLMClient(ctx=ctx)
    
    # 构建消息
    messages = [
        SystemMessage(content=sp),
        HumanMessage(content=user_prompt_content)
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
    
    return FitnessAdapterOutput(
        fitness_content=response_text
    )
