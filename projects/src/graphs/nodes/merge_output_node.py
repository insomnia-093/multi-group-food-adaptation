from langchain_core.runnables import RunnableConfig
from graphs.state import MergeOutputInput, MergeOutputOutput
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime


def merge_output_node(state: MergeOutputInput, config: RunnableConfig, runtime: Runtime[Context]) -> MergeOutputOutput:
    """
    title: 整合输出
    desc: 将各分支结果整合成结构化JSON，包含基础信息、专属内容和适配建议
    integrations: 
    """
    ctx = runtime.context
    
    # 根据用户群体选择对应的适配内容
    group_specific_content = ""
    if state.user_group == "老年人":
        group_specific_content = state.elderly_content
    elif state.user_group == "孕妇":
        group_specific_content = state.pregnant_content
    elif state.user_group == "健身人群":
        group_specific_content = state.fitness_content
    elif state.user_group == "幼儿家长":
        group_specific_content = state.child_content
    
    # 构建结构化结果
    final_result = {
        "basic_info": {
            "dish_name": state.dish_name,
            "ingredients": state.ingredients,
            "nutrition": state.nutrition,
            "allergens": state.allergens,
            "ingredient_text": state.ingredient_text
        },
        "user_group": state.user_group,
        "group_specific_content": group_specific_content,
        "all_adaptations": {
            "elderly_content": state.elderly_content,
            "pregnant_content": state.pregnant_content,
            "fitness_content": state.fitness_content,
            "child_content": state.child_content
        }
    }
    
    return MergeOutputOutput(
        final_result=final_result
    )
