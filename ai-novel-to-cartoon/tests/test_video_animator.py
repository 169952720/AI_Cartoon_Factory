import os
import sys
import unittest
from unittest.mock import Mock, patch

# 添加项目根目录到 Python 路径
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.visual_generator.video_animator import VideoAnimator
from src.visual_generator.jimeng_client import JimengClient


class TestVideoAnimator(unittest.TestCase):
    """测试视频动画师"""
    
    def setUp(self):
        """设置测试环境"""
        # 创建临时目录
        self.test_dir = os.path.join(os.path.dirname(__file__), 'test_video_output')
        os.makedirs(self.test_dir, exist_ok=True)
        
        # 创建模拟的 JimengClient
        self.mock_jimeng = Mock(spec=JimengClient)
        self.mock_jimeng.image_to_video.return_value = "test_video_path.mp4"
        
        # 创建视频动画师实例
        self.animator = VideoAnimator(self.mock_jimeng, self.test_dir)
    
    def tearDown(self):
        """清理测试环境"""
        # 删除测试目录
        if os.path.exists(self.test_dir):
            for file in os.listdir(self.test_dir):
                file_path = os.path.join(self.test_dir, file)
                if os.path.isfile(file_path):
                    os.remove(file_path)
            os.rmdir(self.test_dir)
    
    def test_animate_character(self):
        """测试为角色生成动画"""
        character_design = {
            "name": "测试角色",
            "description": "勇敢的英雄",
            "front_view_path": "test_character_image.png"
        }
        
        # 生成动画
        video_path = self.animator.animate_character(character_design)
        
        # 验证结果
        self.assertIsNotNone(video_path)
        self.mock_jimeng.image_to_video.assert_called_once()
    
    def test_animate_scene(self):
        """测试为场景生成动画"""
        scene_info = {
            "name": "测试场景",
            "description": "美丽的森林",
            "image_path": "test_scene_image.png"
        }
        
        # 生成动画
        video_path = self.animator.animate_scene(scene_info)
        
        # 验证结果
        self.assertIsNotNone(video_path)
        self.mock_jimeng.image_to_video.assert_called_once()
    
    def test_animate_storyboard(self):
        """测试为故事板生成动画序列"""
        storyboard = [
            {
                "character": {
                    "name": "角色1",
                    "description": "勇敢的英雄",
                    "front_view_path": "test_character1.png"
                }
            },
            {
                "scene": {
                    "name": "场景1",
                    "description": "美丽的森林",
                    "image_path": "test_scene1.png"
                }
            }
        ]
        
        # 生成动画序列
        video_path = self.animator.animate_storyboard(storyboard)
        
        # 验证结果
        self.assertIsNotNone(video_path)
        self.assertEqual(self.mock_jimeng.image_to_video.call_count, 2)
    
    def test_batch_animate_characters(self):
        """测试批量为角色生成动画"""
        character_designs = [
            {
                "name": "角色1",
                "description": "勇敢的英雄",
                "front_view_path": "test_character1.png"
            },
            {
                "name": "角色2",
                "description": "美丽的女主角",
                "front_view_path": "test_character2.png"
            }
        ]
        
        # 批量生成动画
        results = self.animator.batch_animate_characters(character_designs)
        
        # 验证结果
        self.assertEqual(len(results), 2)
        self.assertEqual(self.mock_jimeng.image_to_video.call_count, 2)
    
    def test_batch_animate_scenes(self):
        """测试批量为场景生成动画"""
        scenes = [
            {
                "name": "场景1",
                "description": "美丽的森林",
                "image_path": "test_scene1.png"
            },
            {
                "name": "场景2",
                "description": "神秘的洞穴",
                "image_path": "test_scene2.png"
            }
        ]
        
        # 批量生成动画
        results = self.animator.batch_animate_scenes(scenes)
        
        # 验证结果
        self.assertEqual(len(results), 2)
        self.assertEqual(self.mock_jimeng.image_to_video.call_count, 2)
    
    def test_get_animation_templates(self):
        """测试获取动画模板"""
        templates = self.animator.get_animation_templates()
        
        # 验证结果
        self.assertIsInstance(templates, dict)
        self.assertIn("basic", templates)
        self.assertIn("action", templates)
        self.assertIn("emotional", templates)
        self.assertIn("cinematic", templates)
    
    def test_estimate_animation_cost(self):
        """测试估算动画成本"""
        cost = self.animator.estimate_animation_cost()
        
        # 验证结果
        self.assertIsInstance(cost, float)
        self.assertGreater(cost, 0)


if __name__ == '__main__':
    unittest.main()