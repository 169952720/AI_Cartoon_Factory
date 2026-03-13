import os
import sys
import unittest
from unittest.mock import Mock, patch

# 添加项目根目录到 Python 路径
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.visual_generator.character_designer import CharacterDesigner, CharacterDesign
from src.visual_generator.jimeng_client import JimengClient


class TestCharacterDesigner(unittest.TestCase):
    """测试角色设计师"""
    
    def setUp(self):
        """设置测试环境"""
        # 创建临时目录
        self.test_dir = os.path.join(os.path.dirname(__file__), 'test_data')
        os.makedirs(self.test_dir, exist_ok=True)
        
        # 创建模拟的 JimengClient
        self.mock_jimeng = Mock(spec=JimengClient)
        self.mock_jimeng.generate_character_image.return_value = "test_image_path.png"
        self.mock_jimeng.text_to_image.return_value = "test_image_path.png"
        
        # 创建设计师实例
        self.designer = CharacterDesigner(self.mock_jimeng, self.test_dir)
    
    def tearDown(self):
        """清理测试环境"""
        # 删除测试文件
        for file in os.listdir(self.test_dir):
            if file.endswith('_design.json'):
                os.remove(os.path.join(self.test_dir, file))
        
        # 删除测试目录
        if os.path.exists(self.test_dir):
            os.rmdir(self.test_dir)
    
    def test_determine_design_type(self):
        """测试自动确定设计类型"""
        # 测试英雄类型
        hero_info = {"description": "勇敢的英雄，正义的化身"}
        self.assertEqual(self.designer._determine_design_type(hero_info), "hero")
        
        # 测试女主角类型
        heroine_info = {"description": "美丽的女主角，智慧勇敢"}
        self.assertEqual(self.designer._determine_design_type(heroine_info), "heroine")
        
        # 测试反派类型
        villain_info = {"description": "邪恶的反派，强大而狡猾"}
        self.assertEqual(self.designer._determine_design_type(villain_info), "villain")
        
        # 测试怪物类型
        monster_info = {"description": "可怕的怪物，力大无穷"}
        self.assertEqual(self.designer._determine_design_type(monster_info), "monster")
        
        # 测试配角类型
        support_info = {"description": "普通的村民，善良友好"}
        self.assertEqual(self.designer._determine_design_type(support_info), "support")
    
    def test_design_character(self):
        """测试设计角色"""
        character_info = {
            "id": "test_char_1",
            "name": "测试角色",
            "description": "勇敢的英雄"
        }
        
        # 设计角色
        design = self.designer.design_character(character_info, design_type="hero")
        
        # 验证设计结果
        self.assertIsInstance(design, CharacterDesign)
        self.assertEqual(design.character_id, "test_char_1")
        self.assertEqual(design.name, "测试角色")
        self.assertEqual(design.design_type, "hero")
        self.assertIsNotNone(design.front_view_path)
        self.assertIsNotNone(design.side_view_path)
        self.assertIsNotNone(design.back_view_path)
        self.assertIsNotNone(design.expression_sheet_path)
        self.assertIsNotNone(design.action_sheet_path)
        self.assertIsNotNone(design.design_sheet_path)
    
    def test_batch_design_characters(self):
        """测试批量设计角色"""
        characters_info = [
            {
                "id": "char_1",
                "name": "角色1",
                "description": "勇敢的英雄"
            },
            {
                "id": "char_2",
                "name": "角色2",
                "description": "美丽的女主角"
            }
        ]
        
        # 批量设计角色
        designs = self.designer.batch_design_characters(characters_info)
        
        # 验证设计结果
        self.assertEqual(len(designs), 2)
        self.assertIsInstance(designs[0], CharacterDesign)
        self.assertIsInstance(designs[1], CharacterDesign)
    
    def test_save_and_load_design(self):
        """测试保存和加载设计"""
        character_info = {
            "id": "test_char_save",
            "name": "测试角色",
            "description": "勇敢的英雄"
        }
        
        # 设计并保存角色
        design = self.designer.design_character(character_info, save_to_file=True)
        
        # 加载设计
        loaded_design = self.designer.load_design("test_char_save")
        
        # 验证加载结果
        self.assertIsInstance(loaded_design, CharacterDesign)
        self.assertEqual(loaded_design.character_id, design.character_id)
        self.assertEqual(loaded_design.name, design.name)
    
    def test_list_designs(self):
        """测试列出所有设计"""
        # 创建两个角色设计
        character_info1 = {
            "id": "char_list_1",
            "name": "角色1",
            "description": "勇敢的英雄"
        }
        
        character_info2 = {
            "id": "char_list_2",
            "name": "角色2",
            "description": "美丽的女主角"
        }
        
        self.designer.design_character(character_info1, save_to_file=True)
        self.designer.design_character(character_info2, save_to_file=True)
        
        # 列出所有设计
        designs = self.designer.list_designs()
        
        # 验证结果
        self.assertEqual(len(designs), 2)
    
    def test_update_design(self):
        """测试更新设计"""
        character_info = {
            "id": "test_char_update",
            "name": "测试角色",
            "description": "勇敢的英雄"
        }
        
        # 设计并保存角色
        design = self.designer.design_character(character_info, save_to_file=True)
        
        # 更新设计
        design.name = "更新后的角色"
        design.description = "更新后的描述"
        success = self.designer.update_design(design)
        
        # 验证更新结果
        self.assertTrue(success)
        loaded_design = self.designer.load_design("test_char_update")
        self.assertEqual(loaded_design.name, "更新后的角色")
        self.assertEqual(loaded_design.description, "更新后的描述")
    
    def test_delete_design(self):
        """测试删除设计"""
        character_info = {
            "id": "test_char_delete",
            "name": "测试角色",
            "description": "勇敢的英雄"
        }
        
        # 设计并保存角色
        self.designer.design_character(character_info, save_to_file=True)
        
        # 删除设计
        success = self.designer.delete_design("test_char_delete")
        
        # 验证删除结果
        self.assertTrue(success)
        loaded_design = self.designer.load_design("test_char_delete")
        self.assertIsNone(loaded_design)


if __name__ == '__main__':
    unittest.main()