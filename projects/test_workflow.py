#!/usr/bin/env python3
"""测试工作流并输出详细结果"""

import os
import sys

# 添加src目录到Python路径
workspace_path = os.getenv('COZE_WORKSPACE_PATH', '.')
src_path = os.path.join(workspace_path, 'src')
sys.path.insert(0, workspace_path)
sys.path.insert(0, src_path)

from graphs.graph import main_graph
from utils.file.file import File

def test_workflow():
    print("=" * 80)
    print("开始测试多群体适配的菜品图像解析系统")
    print("=" * 80)
    
    # 准备输入
    input_data = {
        "dish_image": File(
            url="https://coze-coding-mockdata.tos-cn-beijing.volces.com/img_h2HBIOL.jpeg",
            file_type="image"
        ),
        "user_group": "老年人",
        "user_preference": ""
    }
    
    print("\n📥 输入参数:")
    print(f"  - 菜品图片: {input_data['dish_image'].url}")
    print(f"  - 用户群体: {input_data['user_group']}")
    print(f"  - 个性化需求: {input_data['user_preference']}")
    
    print("\n🔄 开始执行工作流...")
    
    # 调用工作流
    try:
        # 使用同步调用
        result = main_graph.invoke(input_data)
        
        print("\n✅ 工作流执行成功！")
        print("\n📤 输出结果:")
        print("=" * 80)
        
        # 格式化输出结果
        import json
        print(f"Result type: {type(result)}")
        print(f"Result: {result}")
        
        if result is None:
            print("\n⚠️  警告: 工作流返回了None")
            return
        
        # 尝试直接访问属性
        if hasattr(result, 'model_dump'):
            print("\nResult.model_dump():")
            result_dict = result.model_dump()
            # 将File对象转换为字典
            if 'dish_image' in result_dict and hasattr(result_dict['dish_image'], 'model_dump'):
                result_dict['dish_image'] = result_dict['dish_image'].model_dump()
            print(json.dumps(result_dict, ensure_ascii=False, indent=2))
        elif isinstance(result, dict):
            print("\nResult as dict:")
            # 将File对象转换为字典
            result_copy = result.copy()
            if 'dish_image' in result_copy and hasattr(result_copy['dish_image'], 'model_dump'):
                result_copy['dish_image'] = result_copy['dish_image'].model_dump()
            print(json.dumps(result_copy, ensure_ascii=False, indent=2))
        
        # 尝试获取final_result
        final_result = result.get("final_result", {}) if isinstance(result, dict) else {}
        
        print("\n" + "=" * 80)
        print("📊 结果摘要:")
        print("=" * 80)
        
        # 基础信息（直接从result获取）
        print(f"\n🍽️  菜品基础信息:")
        print(f"  - 菜品名称: {result.get('dish_name', 'N/A')}")
        ingredients = result.get('ingredients', [])
        print(f"  - 主要食材: {', '.join(ingredients) if ingredients else 'N/A'}")
        allergens = result.get('allergens', [])
        print(f"  - 过敏原: {', '.join(allergens) if allergens else '无'}")
        print(f"  - 配料表: {result.get('ingredient_text', 'N/A')}")
        
        # 营养数据
        nutrition = result.get('nutrition', {})
        if nutrition:
            print(f"\n📈 营养数据 (每100g):")
            print(f"  - 热量: {nutrition.get('calories_per_100g', 'N/A')} kcal")
            print(f"  - 蛋白质: {nutrition.get('protein_per_100g', 'N/A')} g")
            print(f"  - 脂肪: {nutrition.get('fat_per_100g', 'N/A')} g")
            print(f"  - 碳水化合物: {nutrition.get('carbs_per_100g', 'N/A')} g")
        
        # 用户群体
        user_group = result.get('user_group', 'N/A')
        print(f"\n👥 用户群体: {user_group}")
        
        # 专属内容（根据用户群体获取）
        group_content_key = f"{user_group}_content"
        group_specific_content = result.get(group_content_key, '')
        if group_specific_content:
            print(f"\n📝 专属适配内容:")
            # 将换行符格式化显示
            formatted_content = group_specific_content.replace('\\n', '\n')
            for line in formatted_content.split('\n'):
                print(f"  {line}")
        
        # 所有适配内容
        print(f"\n🎯 所有群体适配内容:")
        for group in ["elderly_content", "pregnant_content", "fitness_content", "child_content"]:
            content = result.get(group, '')
            if content:
                print(f"\n  {group}:")
                formatted_content = content.replace('\\n', '\n')
                lines = formatted_content.split('\n')
                # 只显示前8行
                for line in lines[:8]:
                    print(f"    {line}")
                if len(lines) > 8:
                    print(f"    ... (还有{len(lines) - 8}行)")
        
        # final_result（如果存在）
        if final_result:
            print(f"\n📦 整合结果 (final_result):")
            print(f"  - basic_info: {final_result.get('basic_info', {})}")
            print(f"  - user_group: {final_result.get('user_group', 'N/A')}")
            print(f"  - group_specific_content length: {len(final_result.get('group_specific_content', ''))} characters")
        
        print("\n" + "=" * 80)
        print("✨ 测试完成！")
        print("=" * 80)
        
    except Exception as e:
        print(f"\n❌ 工作流执行失败: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_workflow()
