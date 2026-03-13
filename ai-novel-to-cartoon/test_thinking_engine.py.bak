import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from remix_optimizer.thinking_engine import ThinkingEngine
import logging

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

print("=" * 80)
print("AI思考引擎测试")
print("=" * 80)

# 创建思考引擎
engine = ThinkingEngine()

# 测试查询
test_query = {
    "task": "创建一个故事角色",
    "requirements": "需要一个有独特背景的主角",
    "constraints": "避免使用常见的套路"
}

print(f"\n测试查询: {test_query}")
print(f"\n开始思考...")

# 执行思考
result = engine.think_before_response(
    test_query,
    query_type="creative",
    context={"domain": "story_writing"}
)

if "error" not in result:
    print(f"\n✅ 思考成功完成！")
    print(f"思考风格: {result['thinking_style']}")
    print(f"置信度: {result['confidence']:.2f}")
    print(f"思考质量: {result.get('thought_quality', 0):.2f}")
    print(f"思考时间: {result['thinking_time']:.2f}秒")
    
    # 显示思考阶段
    print(f"\n📋 完成的思考阶段:")
    for i, stage in enumerate(result["stages_completed"], 1):
        stage_name = stage.value if hasattr(stage, 'value') else stage
        print(f"  {i}. {stage_name}")
    
    # 显示时间线
    print(f"\n⏱️  思考时间线:")
    for i, timeline in enumerate(result.get("timeline", []), 1):
        print(f"  {i}. {timeline.get('stage', 'unknown')}: {timeline.get('duration', 0):.3f}秒, {timeline.get('thought_count', 0)}个思考")
    
    # 显示所有思考内容
    print(f"\n💭 完整思考过程:")
    for i, thought in enumerate(result["thoughts"], 1):
        print(f"\n  === 阶段 {i}: {thought.get('stage', 'unknown')} ===")
        for j, point in enumerate(thought.get("content", []), 1):
            print(f"    {j}. {point}")
else:
    print(f"\n❌ 思考失败: {result.get('error', '未知错误')}")

print(f"\n{'=' * 80}")
print("测试完成!")
print(f"{'=' * 80}")

engine.clear_history()
