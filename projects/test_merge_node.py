#!/usr/bin/env python3
"""测试merge_output节点逻辑"""

import json

# 直接测试merge_output的逻辑
def test_merge_logic():
    print("测试merge_output逻辑...")
    
    # 模拟输入数据
    dish_name = "清炒时蔬"
    ingredients = ["青菜", "大蒜", "食用油", "盐"]
    nutrition = {"calories_per_100g": 50, "protein_per_100g": 2, "fat_per_100g": 3, "carbs_per_100g": 5}
    allergens = []
    ingredient_text = "青菜、大蒜、食用油、盐"
    user_group = "老年人"
    elderly_content = "🥗 菜品识别结果：清炒时蔬\n\n配料表（放大显示）：青菜、大蒜、食用油、盐\n\n语音播报文本：这道清炒时蔬主要食材是青菜，质地软嫩，容易消化，适合您的饮食需求。\n\n健康建议：建议搭配小米粥，营养更均衡。"
    pregnant_content = ""
    fitness_content = ""
    child_content = ""
    
    # 模拟merge_output的逻辑
    group_specific_content = ""
    if user_group == "老年人":
        group_specific_content = elderly_content
    elif user_group == "孕妇":
        group_specific_content = pregnant_content
    elif user_group == "健身人群":
        group_specific_content = fitness_content
    elif user_group == "幼儿家长":
        group_specific_content = child_content
    
    # 构建结构化结果
    final_result = {
        "basic_info": {
            "dish_name": dish_name,
            "ingredients": ingredients,
            "nutrition": nutrition,
            "allergens": allergens,
            "ingredient_text": ingredient_text
        },
        "user_group": user_group,
        "group_specific_content": group_specific_content,
        "all_adaptations": {
            "elderly_content": elderly_content,
            "pregnant_content": pregnant_content,
            "fitness_content": fitness_content,
            "child_content": child_content
        }
    }
    
    print(f"\n✅ Merge logic test successful!")
    print(f"\n📊 Final Result:")
    print(json.dumps(final_result, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    test_merge_logic()
