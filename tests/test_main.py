#!/usr/bin/env python3
"""
厚皮橙菜谱推荐系统 - 验收测试
"""

import unittest
import sys
import os

# 添加父目录到路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from main import (
    normalize_ingredient,
    match_recipe,
    filter_by_meal_time,
    calculate_nutrition_score,
    recommend_recipes,
    get_nutrition_tips
)


class TestIngredientNormalization(unittest.TestCase):
    """测试食材标准化"""
    
    def test_egg_alias(self):
        """测试鸡蛋别名"""
        result = normalize_ingredient("蛋")
        self.assertIn("鸡蛋", result)
    
    def test_beef_alias(self):
        """测试牛肉别名"""
        result = normalize_ingredient("牛柳")
        self.assertIn("牛肉", result)
    
    def test_tomato_alias(self):
        """测试番茄别名"""
        result = normalize_ingredient("西红柿")
        self.assertIn("番茄", result)


class TestRecipeMatching(unittest.TestCase):
    """测试菜谱匹配"""
    
    def test_match_recipe_basic(self):
        """基础匹配测试"""
        recipe = {
            "name": "番茄炒蛋",
            "ingredients": ["番茄", "鸡蛋"]
        }
        available = ["番茄", "鸡蛋", "葱"]
        score = match_recipe(recipe, available)
        self.assertGreaterEqual(score, 1, "应该匹配到至少1个食材")
    
    def test_match_recipe_no_match(self):
        """无匹配测试"""
        recipe = {
            "name": "红烧肉",
            "ingredients": ["五花肉", "冰糖"]
        }
        available = ["番茄", "鸡蛋"]
        score = match_recipe(recipe, available)
        self.assertEqual(score, 0, "不相关的食材应该匹配为0")
    
    def test_match_recipe_partial(self):
        """部分匹配测试"""
        recipe = {
            "name": "黑椒牛柳",
            "ingredients": ["牛肉", "青椒", "黑胡椒"]
        }
        available = ["牛肉", "鸡蛋"]
        score = match_recipe(recipe, available)
        self.assertEqual(score, 1, "部分匹配应该得1分")


class TestMealTimeFiltering(unittest.TestCase):
    """测试餐次筛选"""
    
    def test_filter_breakfast(self):
        """测试早餐筛选"""
        recipes = [
            {"name": "燕麦鸡蛋碗", "tags": ["早餐", "快手"]},
            {"name": "黑椒牛柳", "tags": ["午餐", "快手"]}
        ]
        result = filter_by_meal_time(recipes, "breakfast")
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["name"], "燕麦鸡蛋碗")
    
    def test_filter_lunch(self):
        """测试午餐筛选"""
        recipes = [
            {"name": "燕麦鸡蛋碗", "tags": ["早餐", "快手"]},
            {"name": "黑椒牛柳", "tags": ["午餐", "快手"]},
            {"name": "窝蛋牛肉粥", "tags": ["早餐", "暖胃"]}
        ]
        result = filter_by_meal_time(recipes, "lunch")
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]["name"], "黑椒牛柳")


class TestNutritionScoring(unittest.TestCase):
    """测试营养评分"""
    
    def test_basic_score(self):
        """基础分测试"""
        recipe = {"tags": ["午餐", "快手"]}
        score = calculate_nutrition_score(recipe, "晴", "夏")
        self.assertGreaterEqual(score, 60, "基础分应>=60")
    
    def test_weather_bonus(self):
        """天气加分测试"""
        recipe = {"tags": ["凉拌"]}
        hot_score = calculate_nutrition_score(recipe, "热", "夏")
        normal_score = calculate_nutrition_score(recipe, "晴", "夏")
        self.assertGreater(hot_score, normal_score, "热天凉拌菜应加分")


class TestRecommendRecipes(unittest.TestCase):
    """测试推荐功能"""
    
    def test_recommend_breakfast(self):
        """早餐推荐测试"""
        result = recommend_recipes(
            ingredients="燕麦,鸡蛋,牛奶",
            weather="晴",
            season="夏",
            meal_time="breakfast",
            people=2
        )
        self.assertEqual(result["meal_time"], "breakfast")
        self.assertGreaterEqual(len(result["recommendations"]), 1)
        # 检查返回数据结构
        if result["recommendations"]:
            rec = result["recommendations"][0]
            self.assertIn("name", rec)
            self.assertIn("video_url", rec)
            self.assertIn("steps", rec)
    
    def test_recommend_lunch(self):
        """午餐推荐测试"""
        result = recommend_recipes(
            ingredients="牛肉,青椒,洋葱",
            weather="热",
            season="夏",
            meal_time="lunch",
            people=3
        )
        self.assertEqual(result["meal_time"], "lunch")
        self.assertEqual(result["people"], 3)
    
    def test_recommend_dinner(self):
        """晚餐推荐测试"""
        result = recommend_recipes(
            ingredients="青菜,蒜",
            weather="晴",
            season="夏",
            meal_time="dinner",
            people=2
        )
        self.assertEqual(result["meal_time"], "dinner")
        self.assertEqual(result["people"], 2)
    
    def test_recommend_with_video_url(self):
        """视频链接测试"""
        result = recommend_recipes(
            ingredients="鸡蛋,燕麦",
            weather="晴",
            season="夏",
            meal_time="breakfast",
            people=2
        )
        for rec in result["recommendations"]:
            self.assertTrue(
                rec.get("video_url", "").startswith("https://"),
                "视频链接应该是有效的 HTTPS URL"
            )
    
    def test_recommend_with_steps(self):
        """做法步骤测试"""
        result = recommend_recipes(
            ingredients="番茄,鸡蛋",
            weather="晴",
            season="夏",
            meal_time="dinner",
            people=2
        )
        for rec in result["recommendations"]:
            self.assertIsInstance(rec.get("steps"), list)
            self.assertGreater(len(rec.get("steps", [])), 0)


class TestNutritionTips(unittest.TestCase):
    """测试营养建议"""
    
    def test_nutrition_tips_content(self):
        """内容测试"""
        tips = get_nutrition_tips("lunch", 4)
        self.assertIn("4", tips)  # 应包含人数
        self.assertIn("午餐", tips)  # 应包含餐次
    
    def test_nutrition_tips_breakfast(self):
        """早餐建议"""
        tips = get_nutrition_tips("breakfast", 2)
        self.assertIn("早餐", tips)
        self.assertIn("碳水", tips)
    
    def test_nutrition_tips_dinner(self):
        """晚餐建议"""
        tips = get_nutrition_tips("dinner", 3)
        self.assertIn("晚餐", tips)
        self.assertIn("清淡", tips)


def run_tests():
    """运行所有测试"""
    print("=" * 60)
    print("厚皮橙菜谱推荐系统 - 验收测试")
    print("=" * 60)
    
    # 创建测试套件
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # 添加测试类
    suite.addTests(loader.loadTestsFromTestCase(TestIngredientNormalization))
    suite.addTests(loader.loadTestsFromTestCase(TestRecipeMatching))
    suite.addTests(loader.loadTestsFromTestCase(TestMealTimeFiltering))
    suite.addTests(loader.loadTestsFromTestCase(TestNutritionScoring))
    suite.addTests(loader.loadTestsFromTestCase(TestRecommendRecipes))
    suite.addTests(loader.loadTestsFromTestCase(TestNutritionTips))
    
    # 运行测试
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    # 输出汇总
    print("\n" + "=" * 60)
    print("测试汇总")
    print("=" * 60)
    print(f"测试总数: {result.testsRun}")
    print(f"成功: {result.testsRun - len(result.failures) - len(result.errors)}")
    print(f"失败: {len(result.failures)}")
    print(f"错误: {len(result.errors)}")
    print("=" * 60)
    
    return result.wasSuccessful()


if __name__ == "__main__":
    success = run_tests()
    sys.exit(0 if success else 1)
