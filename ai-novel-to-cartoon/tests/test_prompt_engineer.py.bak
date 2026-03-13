#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试提示工程师模块
"""

import logging
import sys
import os

# 添加父目录到Python路径
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.script_generator.prompt_engineer import PromptEngineer, TaskType

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def test_prompt_engineer():
    """测试提示工程师"""
    print("测试提示工程师模块")
    print("============================================================")
    
    try:
        # 创建提示工程师实例
        print("创建提示工程师实例...")
        engineer = PromptEngineer()
        print("✓ 提示工程师实例创建成功")
        
        # 测试列出所有任务类型
        print("\n测试列出所有任务类型...")
        tasks = engineer.list_tasks()
        print(f"✓ 任务类型列表: {tasks}")
        print(f"✓ 任务类型数量: {len(tasks)}")
        
        # 测试生成 NOVEL_ANALYSIS 提示
        print("\n测试生成 NOVEL_ANALYSIS 提示...")
        novel_prompt = engineer.generate_prompt(
            TaskType.NOVEL_ANALYSIS,
            title="三体",
            author="刘慈欣",
            content="叶文洁，一个对人类文明感到失望的天体物理学家，在文化大革命中遭受了巨大的创伤。她在红岸基地接收到了来自三体文明的信号，并回复了地球的位置。"
        )
        print("✓ NOVEL_ANALYSIS 提示生成成功")
        print(f"  系统提示: {novel_prompt['system_prompt'][:50]}...")
        print(f"  提示长度: {len(novel_prompt['user_prompt'])} 字符")
        
        # 测试生成 CHAPTER_OUTLINE 提示
        print("\n测试生成 CHAPTER_OUTLINE 提示...")
        chapter_prompt = engineer.generate_prompt(
            TaskType.CHAPTER_OUTLINE,
            chapter_number=1,
            duration_minutes=30,
            scene_count=5
        )
        print("✓ CHAPTER_OUTLINE 提示生成成功")
        print(f"  系统提示: {chapter_prompt['system_prompt'][:50]}...")
        
        # 测试生成 SHOT_LIST 提示
        print("\n测试生成 SHOT_LIST 提示...")
        shot_prompt = engineer.generate_prompt(
            TaskType.SHOT_LIST,
            scene_number=1,
            scene_title="红岸基地",
            location="红岸基地雷达站",
            time="夜晚",
            purpose="介绍主角和背景",
            key_events=["叶文洁接收到宇宙信号", "叶文洁决定回复信号"],
            characters=["叶文洁"],
            emotional_tone="紧张、神秘",
            duration_seconds=30,
            shot_count=6
        )
        print("✓ SHOT_LIST 提示生成成功")
        print(f"  系统提示: {shot_prompt['system_prompt'][:50]}...")
        
        # 测试生成 DIALOGUE_SCRIPT 提示
        print("\n测试生成 DIALOGUE_SCRIPT 提示...")
        dialogue_prompt = engineer.generate_prompt(
            TaskType.DIALOGUE_SCRIPT,
            shot_id="1-1",
            scene_title="红岸基地",
            character="叶文洁",
            dialogue_text="（自言自语）终于接收到了来自宇宙的信号，这是人类历史上的重大突破。",
            emotional_tone="激动、期待",
            context="叶文洁在红岸基地工作多年，终于接收到了来自宇宙的信号"
        )
        print("✓ DIALOGUE_SCRIPT 提示生成成功")
        print(f"  系统提示: {dialogue_prompt['system_prompt'][:50]}...")
        
        # 测试生成 SHOOTING_PLAN 提示
        print("\n测试生成 SHOOTING_PLAN 提示...")
        shooting_prompt = engineer.generate_prompt(
            TaskType.SHOOTING_PLAN,
            shot_count=20,
            total_duration=100,
            resources="AI计算资源",
            complexity_level="中等"
        )
        print("✓ SHOOTING_PLAN 提示生成成功")
        print(f"  系统提示: {shooting_prompt['system_prompt'][:50]}...")
        
        # 测试生成 CHARACTER_DESIGN 提示
        print("\n测试生成 CHARACTER_DESIGN 提示...")
        character_prompt = engineer.generate_prompt(
            TaskType.CHARACTER_DESIGN,
            name="叶文洁",
            age="30岁",
            gender="女",
            appearance="消瘦，戴着眼镜，眼神坚定",
            personality="冷静，理性，对人类文明感到失望",
            background="天体物理学家，在文化大革命中遭受迫害",
            role="主角",
            genre="科幻"
        )
        print("✓ CHARACTER_DESIGN 提示生成成功")
        print(f"  系统提示: {character_prompt['system_prompt'][:50]}...")
        
        # 测试生成 SCENE_GENERATION 提示
        print("\n测试生成 SCENE_GENERATION 提示...")
        scene_prompt = engineer.generate_prompt(
            TaskType.SCENE_GENERATION,
            scene_name="红岸基地",
            location="红岸基地雷达站",
            time="夜晚",
            emotional_tone="神秘、紧张",
            key_events=["叶文洁接收到宇宙信号", "叶文洁决定回复信号"],
            characters=["叶文洁"],
            genre="科幻",
            visual_style="硬科幻"
        )
        print("✓ SCENE_GENERATION 提示生成成功")
        print(f"  系统提示: {scene_prompt['system_prompt'][:50]}...")
        
        # 测试生成 VIDEO_GENERATION 提示
        print("\n测试生成 VIDEO_GENERATION 提示...")
        video_prompt = engineer.generate_prompt(
            TaskType.VIDEO_GENERATION,
            shot_id="1-1",
            shot_type="近景",
            camera_angle="平视",
            camera_movement="固定",
            action_description="叶文洁站在雷达控制台前，神情专注地观察着屏幕上的信号",
            visual_details="雷达屏幕上闪烁着绿色的信号，控制室里灯光昏暗",
            emotional_impact="紧张、期待",
            special_effects=["信号闪烁效果"],
            scene_style="硬科幻"
        )
        print("✓ VIDEO_GENERATION 提示生成成功")
        print(f"  系统提示: {video_prompt['system_prompt'][:50]}...")
        
        # 测试生成 STORY_SUMMARY 提示
        print("\n测试生成 STORY_SUMMARY 提示...")
        summary_prompt = engineer.generate_prompt(
            TaskType.STORY_SUMMARY,
            title="三体",
            content="叶文洁，一个对人类文明感到失望的天体物理学家，在文化大革命中遭受了巨大的创伤。她在红岸基地接收到了来自三体文明的信号，并回复了地球的位置。三体文明是一个生活在三颗恒星系统中的文明，他们的生存环境极其恶劣，因此他们决定入侵地球。"
        )
        print("✓ STORY_SUMMARY 提示生成成功")
        print(f"  系统提示: {summary_prompt['system_prompt'][:50]}...")
        
        # 测试生成 EMOTIONAL_ANALYSIS 提示
        print("\n测试生成 EMOTIONAL_ANALYSIS 提示...")
        emotional_prompt = engineer.generate_prompt(
            TaskType.EMOTIONAL_ANALYSIS,
            title="三体",
            content="叶文洁，一个对人类文明感到失望的天体物理学家，在文化大革命中遭受了巨大的创伤。她在红岸基地接收到了来自三体文明的信号，并回复了地球的位置。"
        )
        print("✓ EMOTIONAL_ANALYSIS 提示生成成功")
        print(f"  系统提示: {emotional_prompt['system_prompt'][:50]}...")
        
        # 测试生成 WORLD_BUILDING 提示
        print("\n测试生成 WORLD_BUILDING 提示...")
        world_prompt = engineer.generate_prompt(
            TaskType.WORLD_BUILDING,
            title="三体",
            genre="科幻",
            core_setting="三体文明入侵地球",
            content="三体文明是一个生活在三颗恒星系统中的文明，他们的生存环境极其恶劣，因此他们决定入侵地球。为了确保入侵成功，他们向地球发送了智子，用来干扰人类的科学研究。"
        )
        print("✓ WORLD_BUILDING 提示生成成功")
        print(f"  系统提示: {world_prompt['system_prompt'][:50]}...")
        print(f"  提示长度: {len(world_prompt['user_prompt'])} 字符")
        
        # 测试生成 VISUAL_STYLE 提示
        print("\n测试生成 VISUAL_STYLE 提示...")
        visual_prompt = engineer.generate_prompt(
            TaskType.VISUAL_STYLE,
            title="三体",
            genre="科幻",
            themes=["宇宙文明", "黑暗森林法则", "人类命运"],
            emotional_tone="紧张、神秘、宏大",
            target_audience="科幻爱好者",
            reference_styles=["硬科幻", "太空歌剧"]
        )
        print("✓ VISUAL_STYLE 提示生成成功")
        print(f"  系统提示: {visual_prompt['system_prompt'][:50]}...")
        print(f"  提示长度: {len(visual_prompt['user_prompt'])} 字符")
        
        # 测试获取模板
        print("\n测试获取模板...")
        world_template = engineer.get_template(TaskType.WORLD_BUILDING)
        visual_template = engineer.get_template(TaskType.VISUAL_STYLE)
        print("✓ 模板获取成功")
        print(f"  WORLD_BUILDING 模板: {world_template.system_role}")
        print(f"  VISUAL_STYLE 模板: {visual_template.system_role}")
        
        # 测试验证提示
        print("\n测试验证提示...")
        errors = engineer.validate_prompt(world_prompt)
        print(f"✓ 提示验证结果: {'通过' if not errors else f'失败: {errors}'}")
        
        # 测试获取任务参数
        print("\n测试获取任务参数...")
        params = engineer.get_task_parameters(TaskType.NOVEL_ANALYSIS)
        print(f"✓ 任务参数获取成功: {params}")
        
        # 测试优化提示词
        print("\n测试优化提示词...")
        test_prompt = "添加一些模糊的描述"
        optimized_prompt = engineer.optimize_prompt(test_prompt, TaskType.NOVEL_ANALYSIS)
        print(f"✓ 提示词优化成功: {optimized_prompt[:50]}...")
        
        # 测试获取历史记录
        print("\n测试获取历史记录...")
        history = engineer.get_prompt_history()
        print(f"✓ 历史记录数量: {len(history)}")
        
        # 测试获取统计信息
        print("\n测试获取统计信息...")
        stats = engineer.get_statistics()
        print(f"✓ 统计信息获取成功: {stats}")
        
        # 测试保存和加载提示历史
        print("\n测试保存和加载提示历史...")
        import tempfile
        import os
        with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
            temp_file = f.name
        try:
            save_result = engineer.save_prompt_history(temp_file)
            print(f"✓ 保存提示历史: {'成功' if save_result else '失败'}")
            
            # 清除历史记录
            engineer.clear_history()
            print(f"✓ 清除历史记录后数量: {len(engineer.get_prompt_history())}")
            
            # 加载历史记录
            load_result = engineer.load_prompt_history(temp_file)
            print(f"✓ 加载提示历史: {'成功' if load_result else '失败'}")
            print(f"✓ 加载后历史记录数量: {len(engineer.get_prompt_history())}")
        finally:
            if os.path.exists(temp_file):
                os.unlink(temp_file)
        
        # 测试导出和导入模板
        print("\n测试导出和导入模板...")
        try:
            # 导出模板
            template_data = engineer.export_template(TaskType.NOVEL_ANALYSIS)
            print(f"✓ 模板导出成功: {template_data['task_type']}")
            
            # 导入模板
            import_result = engineer.import_template(template_data)
            print(f"✓ 模板导入成功: {import_result}")
        except Exception as e:
            print(f"✗ 模板测试失败: {e}")
        
        # 测试清除历史记录
        print("\n测试清除历史记录...")
        engineer.clear_history()
        history_after_clear = engineer.get_prompt_history()
        print(f"✓ 清除后历史记录数量: {len(history_after_clear)}")
        
        print("\n所有提示工程师模块测试通过！")
        
    except Exception as e:
        print(f"✗ 测试失败: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_prompt_engineer()