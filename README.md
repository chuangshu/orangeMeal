# 厚皮橙菜谱推荐系统

根据原材料、天气、季节和时间推荐菜谱，集成东莞天气自动获取。

## 功能

- 🍳 **智能推荐**：根据可用原材料推荐菜谱
- 🌤️ **天气集成**：自动获取东莞天气，推荐适合的菜品
- 📚 **112道菜谱**：早餐29道 + 午餐40道 + 晚餐43道
- ✅ **膳食指南**：符合中国居民膳食指南建议

## 使用方法

```bash
# 克隆或进入项目
cd houpicheng-recipe

# 运行推荐
python3 main.py "原材料" 餐次 人数

# 示例
python3 main.py "鸡蛋,番茄" dinner 2
python3 main.py "鸡翅,蒜" lunch 3 热
```

## 参数说明

- `原材料`：可用食材，逗号分隔
- `餐次`：breakfast / lunch / dinner
- `人数`：就餐人数
- `天气`（可选）：热 / 冷 / 晴 / 雨 / 雾（自动获取东莞天气）

## 菜谱来源

厚皮橙抖音：https://www.douyin.com/user/MS4wLjABAAAAlVAfjJp4JQqjNIFKLDwWDHjjcS11yIMJ2a1kRhLiAD8

## 天气数据

使用 Open-Meteo 免费天气 API：https://open-meteo.com/

## 文件结构

```
houpicheng-recipe/
├── SKILL.md           # Clawdbot Skill 定义
├── README.md          # 本文件
├── main.py            # 主程序
├── recipes_100.json    # 菜谱数据库（112道菜）
└── tests/            # 测试文件
```

## 安装到 Clawdbot

```bash
# 复制到 Clawdbot skills 目录
cp -r houpicheng-recipe /root/.clawdbot/skills/
```

## License

MIT
