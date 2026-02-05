from graphs.nodes.child_adapter_node import child_adapter_node
from graphs.nodes.elderly_adapter_node import elderly_adapter_node
from graphs.nodes.fitness_adapter_node import fitness_adapter_node
from graphs.nodes.image_recognition_node import image_recognition_node
from graphs.nodes.merge_output_node import merge_output_node
from graphs.nodes.pregnant_adapter_node import pregnant_adapter_node
from graphs.state import (
    GlobalState,
    GraphInput,
    GraphOutput,
    UserGroupRoutingInput
)
from langgraph.graph import StateGraph, END


# 条件判断函数：根据用户群体分流
def route_by_user_group(state: UserGroupRoutingInput) -> str:
    """
    title: 用户身份分流
    desc: 根据用户群体（老年人、孕妇、健身人群、幼儿家长）分流到对应的适配节点
    """
    user_group = state.user_group
    if user_group == "老年人":
        return "老年适配"
    elif user_group == "孕妇":
        return "孕妇适配"
    elif user_group == "健身人群":
        return "健身适配"
    elif user_group == "幼儿家长":
        return "幼儿适配"
    else:
        # 默认流向老年适配
        return "老年适配"

# 创建状态图，指定工作流的入参
# 注意：不设置output_schema，让LangGraph返回完整的GlobalState
builder = StateGraph(GlobalState, input_schema=GraphInput)

# 添加节点
builder.add_node("image_recognition", image_recognition_node, metadata={"type": "agent", "llm_cfg": "config/image_recognition_cfg.json"})
builder.add_node("elderly_adapter", elderly_adapter_node, metadata={"type": "agent", "llm_cfg": "config/elderly_adapter_cfg.json"})
builder.add_node("pregnant_adapter", pregnant_adapter_node, metadata={"type": "agent", "llm_cfg": "config/pregnant_adapter_cfg.json"})
builder.add_node("fitness_adapter", fitness_adapter_node, metadata={"type": "agent", "llm_cfg": "config/fitness_adapter_cfg.json"})
builder.add_node("child_adapter", child_adapter_node, metadata={"type": "agent", "llm_cfg": "config/child_adapter_cfg.json"})
builder.add_node("merge_output", merge_output_node)

# 设置入口点
builder.set_entry_point("image_recognition")

# 添加条件分支：根据用户群体分流
builder.add_conditional_edges(
    source="image_recognition",
    path=route_by_user_group,
    path_map={
        "老年适配": "elderly_adapter",
        "孕妇适配": "pregnant_adapter",
        "健身适配": "fitness_adapter",
        "幼儿适配": "child_adapter"
    }
)

# 添加汇聚边：所有适配节点完成后，汇聚到merge_output节点
builder.add_edge(["elderly_adapter", "pregnant_adapter", "fitness_adapter", "child_adapter"], "merge_output")

# 添加结束边
builder.add_edge("merge_output", END)

# 编译图
main_graph = builder.compile()
