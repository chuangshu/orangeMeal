# 厚皮橙菜谱推荐

## 描述
根据原材料、天气、季节、时间和人数推荐厚皮橙风格的菜谱。符合中国居民膳食指南，荤素搭配合理。

## 特性
- 自动获取东莞天气（Open-Meteo API，免费无需注册）
- 112 道菜谱（早餐 29 道 + 午餐 40 道 + 晚餐 43 道）
- 支持电饭煲、微波炉、快手菜等懒人做法
- 符合中国居民膳食指南建议

## 输入参数
| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| ingredients | string | 是 | 可用原材料（逗号分隔） |
| weather | string | 否 | 天气状况（热/冷/晴/雨/雾），自动获取东莞天气 |
| season | string | 否 | 季节 |
| meal_time | string | 是 | 餐次：breakfast/lunch/dinner |
| people | int | 是 | 就餐人数 |

## 输出
推荐菜谱列表，包含：
- 菜名
- 所需食材
- 做法步骤
- 营养搭配说明
- 天气推荐分数

## 来源
厚皮橙抖音：https://www.douyin.com/user/MS4wLjABAAAAlVAfjJp4JQqjNIFKLDwWDHjjcS11yIMJ2a1kRhLiAD8
天气API：https://open-meteo.com/
