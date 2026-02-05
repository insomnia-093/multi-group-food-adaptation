import json
import os

from coze_coding_dev_sdk import LLMClient
from coze_coding_utils.runtime_ctx.context import Context
from graphs.state import PregnantAdapterInput, PregnantAdapterOutput
from jinja2 import Template
from langchain_core.messages import SystemMessage, HumanMessage
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime


def pregnant_adapter_node(state: PregnantAdapterInput, config: RunnableConfig, runtime: Runtime[Context]) -> PregnantAdapterOutput:
    """
    title: 孕妇群体适配
    desc: 为孕妇群体生成适配内容，高亮孕期禁忌食材，提供风险提示和安全替代建议
    integrations: 大语言模型
    """
    ctx = runtime.context
    
    # 从配置文件读取模型配置
    cfg_file = os.path.join(os.getenv("COZE_WORKSPACE_PATH"), config['metadata']['llm_cfg'])
    with open(cfg_file, 'r', encoding='utf-8') as fd:
        _cfg = json.load(fd)
    
    llm_config = _cfg.get("config", {})
    model = llm_config.get("model", "doubao-seed-1-8-251228")
    temperature = llm_config.get("temperature", 0.5)
    max_completion_tokens = llm_config.get("max_completion_tokens", 2048)
    
    sp = _cfg.get("sp", "")
    up = _cfg.get("up", "")
    
    # 使用jinja2模板渲染用户提示词
    up_tpl = Template(up)
    user_prompt_content = up_tpl.render({
        "dish_name": state.dish_name,
        "ingredients": ", ".join(state.ingredients),
        "allergens": ", ".join(state.allergens)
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
    
    return PregnantAdapterOutput(
        pregnant_content=response_text
    )
