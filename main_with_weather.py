#!/usr/bin/env python3
"""
厚皮橙菜谱推荐系统 v3.0 - 集成天气API
根据原材料、天气、季节、时间和人数推荐菜谱
"""

import json
import sys
import os
import urllib.request
from typing import Dict, List
from datetime import datetime

# 东莞经纬度
DONGGUAN_LAT = 23.05
DONGGUAN_LON = 113.74

# 导入菜谱数据库
sys.path.insert(0, os.path.dirname(__file__))
from recipes_expanded import ALL_RECIPES

RECIPES = ALL_RECIPES

# 食材别名映射
INGREDIENT_ALIAS = {
    "鸡蛋": ["蛋", "鸡蛋", "鸡子"],
    "牛肉": ["牛", "牛肉", "牛柳", "牛腩"],
    "青菜": ["菜", "青菜", "蔬菜", "绿叶菜"],
    "番茄": ["西红柿", "番茄"],
    "燕麦": ["麦片", "燕麦片"],
    "鸡肉": ["鸡", "鸡肉", "鸡翅", "鸡腿"],
    "虾": ["虾", "鲜虾", "基围虾"],
    "吐司": ["面包", "土司", "吐司面包"]
}


def get_dongguan_weather() -> Dict:
    """获取东莞天气"""
    try:
        url = f"https://api.open-meteo.com/v1/forecast?latitude={DONGGUAN_LAT}&longitude={DONGGUAN_LON}&current=temperature_2m,weather_code,relative_humidity_2m&timezone=Asia/Shanghai"
        with urllib.request.urlopen(url, timeout=10) as response:
            data = json.loads(response.read().decode())
            current = data.get("current", {})
            code = current.get("weather_code", 0)
            
            # 天气代码映射
            if code == 0:
                weather_desc = "晴朗"
            elif code in [1, 2, 3]:
                weather_desc = "多云"
            elif code in [45, 48]:
                weather_desc = "雾"
            elif code in [51, 53, 55]:
                weather_desc = "小毛毛雨"
            elif code in [61, 63, 65]:
                weather_desc = "小雨"
            elif code in [71, 73, 75]:
                weather_desc = "小雪"
            elif code in [80, 81, 82]:
                weather_desc = "阵雨"
            elif code in [95, 96, 99]:
                weather_desc = "雷暴"
            else:
                weather_desc = "未知"
            
            return {
                "temperature": current.get("temperature_2m", 0),
                "humidity": current.get("relative_humidity_2m", 0),
                "weather_code": code,
                "weather_desc": weather_desc,
                "source": "东莞"
            }
    except Exception as e:
        return {"error": str(e)}


def get_weather_for_cooking(weather_data: Dict) -> str:
    """根据天气判断适合的烹饪方式"""
    temp = weather_data.get("temperature", 20)
    desc = weather_data.get("weather_desc", "")
    
    if temp >= 28:
        return "热"
    elif temp <= 10:
        return "冷"
    elif "雨" in desc or "雪" in desc:
        return "雨"
    elif "雾" in desc:
        return "雾"
    else:
        return "晴"


def normalize_ingredient(ingredient: str) -> List[str]:
    """标准化食材名称"""
    normalized = []
    for key, aliases in INGREDIENT_ALIAS.items():
        if ingredient in aliases or key in ingredient:
            normalized.append(key)
    if not normalized:
        normalized.append(ingredient)
    return normalized


def match_recipe(recipe: Dict, available_ingredients: List[str]) -> int:
    """计算菜谱匹配度"""
    score = 0
    recipe_ingredients = recipe.get("ingredients", [])
    
    for ing in available_ingredients:
        ing_normalized = normalize_ingredient(ing)
        for norm in ing_normalized:
            if any(norm.lower() in ri.lower() or ri.lower() in norm.lower() for ri in recipe_ingredients):
                score += 1
                break
    
    return score


def calculate_nutrition_score(recipe: Dict, weather: str) -> int:
    """计算营养评分"""
    score = 60
    
    weather_bonus = {
        "热": {"凉拌": 10, "清炒": 5, "快手": 3, "冷": 8},
        "冷": {"暖身": 10, "炖菜": 5, "汤": 3, "热": 8},
        "雨": {"汤": 5, "炖菜": 3, "暖身": 3},
        "晴": {"快手": 3, "清炒": 2},
        "雾": {"汤": 3, "快手": 2}
    }
    
    for tag in recipe.get("tags", []):
        if weather in weather_bonus:
            if tag in weather_bonus.get(weather, {}):
                score += weather_bonus[weather][tag]
    
    return min(100, score)


def recommend_with_weather(
    ingredients: str,
    meal_time: str = "lunch",
    people: int = 2,
    auto_weather: bool = True,
    weather: str = None
) -> Dict:
    """
    推荐菜谱（自动获取天气）
    
    Args:
        ingredients: 可用原材料（逗号分隔）
        meal_time: 餐次 (breakfast/lunch/dinner)
        people:就餐人数
        auto_weather: 是否自动获取东莞天气
        weather: 手动指定天气（热/冷/晴/雨）
    """
    # 获取天气
    if auto_weather:
        weather_data = get_dongguan_weather()
        if "error" in weather_data:
            # 如果获取失败，使用默认天气
            effective_weather = weather or "晴"
        else:
            effective_weather = get_weather_for_cooking(weather_data)
            current_temp = weather_data.get("temperature", 0)
            current_humidity = weather_data.get("humidity", 0)
    else:
        weather_data = {"source": "手动"}
        effective_weather = weather or "晴"
    
    # 解析原材料
    available = [ing.strip() for ing in ingredients.split(",")]
    
    # 获取该餐次的菜谱
    all_recipes = RECIPES.get(meal_time, RECIPES["lunch"])
    
    # 筛选匹配菜谱
    matched = []
    for recipe in all_recipes:
        score = match_recipe(recipe, available)
        if score > 0:
            nutrition_score = calculate_nutrition_score(recipe, effective_weather)
            recipe_copy = recipe.copy()
            recipe_copy["match_score"] = score
            recipe_copy["nutrition_score"] = nutrition_score
            matched.append(recipe_copy)
    
    # 按匹配度排序
    matched.sort(key=lambda x: (x["match_score"], x["nutrition_score"]), reverse=True)
    
    # 选择菜品数量
    num_recipes = min(max(2, people), 4)
    
    result = {
        "weather": {
            "condition": effective_weather,
            "source": weather_data.get("source", "手动"),
            "temperature": weather_data.get("temperature"),
            "humidity": weather_data.get("humidity")
        },
        "meal_time": meal_time,
        "people": people,
        "total_available": len(all_recipes),
        "recommendations": matched[:num_recipes],
        "nutrition_tips": get_nutrition_tips(meal_time, people, effective_weather)
    }
    
    return result


def get_nutrition_tips(meal_time: str, people: int, weather: str) -> str:
    """获取营养建议"""
    tips = {
        "breakfast": f"""【{people}人早餐】建议：
• 主食：{int(people * 100)}-{int(people * 150)}g（燕麦/全麦面包）
• 蛋白质：{int(people * 50)}g（鸡蛋/牛奶/豆浆）
• 搭配：水果 + 坚果""",
        
        "lunch": f"""【{people}人午餐】建议（天气{weather}）：
• 主食：{int(people * 150)}-{int(people * 200)}g
• 蛋白质：{int(people * 80)}g（肉类/鱼类/豆制品）
• 蔬菜：{int(people * 200)}-{int(people * 300)}g
• {'天气热建议少油清淡' if weather == '热' else '天气凉建议暖食' if weather == '冷' else '均衡饮食'}""",
        
        "dinner": f"""【{people}人晚餐】建议（天气{weather}）：
• 建议清淡为主
• 蔬菜占比50%以上
• {'推荐凉拌或清炒' if weather == '热' else '推荐暖身炖煮' if weather == '冷' else '荤素搭配'}
• 睡前3小时不进食"""
    }
    
    return tips.get(meal_time, "均衡饮食，荤素搭配")


def main():
    """主入口"""
    if len(sys.argv) < 4:
        print("用法:")
        print("  自动天气: python main_with_weather.py <原材料> <餐次> <人数>")
        print("  手动天气: python main_with_weather.py <原材料> <餐次> <人数> <天气>")
        print("\n示例:")
        print("  python main_with_weather.py \"鸡蛋,番茄\" dinner 2")
        print("  python main_with_weather.py \"鸡翅,蒜\" lunch 2 热")
        print("\n支持的餐次: breakfast, lunch, dinner")
        print("天气选项: 热, 冷, 晴, 雨, 雾")
        sys.exit(1)
    
    ingredients = sys.argv[1]
    meal_time = sys.argv[2]
    people = int(sys.argv[3])
    manual_weather = sys.argv[4] if len(sys.argv) > 4 else None
    
    result = recommend_with_weather(
        ingredients=ingredients,
        meal_time=meal_time,
        people=people,
        auto_weather=(manual_weather is None),
        weather=manual_weather
    )
    
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
