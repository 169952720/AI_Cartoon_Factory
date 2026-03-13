import os
import json
import logging
from dataclasses import dataclass, asdict
from typing import List, Dict, Optional, Any

from .jimeng_client import JimengClient
from ..utils.file_manager import FileManager
from ..utils.progress_tracker import ProgressTracker

logger = logging.getLogger(__name__)


@dataclass
class CharacterDesign:
    """角色设计数据类"""
    character_id: str
    name: str
    description: str
    design_type: str
    front_view_path: Optional[str] = None
    side_view_path: Optional[str] = None
    back_view_path: Optional[str] = None
    expression_sheet_path: Optional[str] = None
    action_sheet_path: Optional[str] = None
    design_sheet_path: Optional[str] = None
    reference_images: List[str] = None
    metadata: Dict[str, Any] = None
    
    def __post_init__(self):
        if self.reference_images is None:
            self.reference_images = []
        if self.metadata is None:
            self.metadata = {}
    
    def save(self, file_path: str) -> bool:
        """保存设计到文件"""
        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(asdict(self), f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            logger.error(f"保存设计文件失败: {e}")
            return False
    
    @classmethod
    def load(cls, file_path: str) -> Optional['CharacterDesign']:
        """从文件加载设计"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            return cls(**data)
        except Exception as e:
            logger.error(f"加载设计文件失败: {e}")
            return None


class CharacterDesigner:
    """角色设计师"""
    
    def __init__(self, jimeng_client: JimengClient, designs_dir: str):
        """
        初始化角色设计师
        
        Args:
            jimeng_client: Jimeng API客户端
            designs_dir: 设计文件保存目录
        """
        self.jimeng_client = jimeng_client
        self.designs_dir = designs_dir
        self.file_manager = FileManager()
        self.progress = ProgressTracker()
        
        # 确保目录存在
        os.makedirs(self.designs_dir, exist_ok=True)
        
        # 设计模板
        self.design_templates = {
            "hero": {
                "name": "英雄",
                "description": "勇敢、正义、强大的主角",
                "front_prompt": "正面视图，英雄形象，充满正义感，健壮身材，坚定的眼神，详细的服装细节，高清品质",
                "side_prompt": "侧面视图，英雄形象，动态姿态，服装细节，阴影效果，高清品质",
                "back_prompt": "背面视图，英雄形象，服装细节，装备特写，高清品质",
                "expression_prompt": "表情表，多种情绪，英雄表情，高清品质",
                "action_prompt": "动作表，战斗姿势，英雄动作，高清品质"
            },
            "heroine": {
                "name": "女主角",
                "description": "美丽、勇敢、智慧的女性主角",
                "front_prompt": "正面视图，女性英雄，美丽优雅，坚定的眼神，详细的服装细节，高清品质",
                "side_prompt": "侧面视图，女性英雄，动态姿态，服装细节，阴影效果，高清品质",
                "back_prompt": "背面视图，女性英雄，服装细节，装备特写，高清品质",
                "expression_prompt": "表情表，多种情绪，女性表情，高清品质",
                "action_prompt": "动作表，战斗姿势，女性动作，高清品质"
            },
            "villain": {
                "name": "反派",
                "description": "邪恶、强大、有魅力的反派角色",
                "front_prompt": "正面视图，反派形象，邪恶气质，锐利的眼神，详细的服装细节，高清品质",
                "side_prompt": "侧面视图，反派形象，动态姿态，服装细节，阴影效果，高清品质",
                "back_prompt": "背面视图，反派形象，服装细节，装备特写，高清品质",
                "expression_prompt": "表情表，多种情绪，反派表情，高清品质",
                "action_prompt": "动作表，战斗姿势，反派动作，高清品质"
            },
            "support": {
                "name": "配角",
                "description": "支持主角的重要配角",
                "front_prompt": "正面视图，配角形象，独特个性，详细的服装细节，高清品质",
                "side_prompt": "侧面视图，配角形象，动态姿态，服装细节，阴影效果，高清品质",
                "back_prompt": "背面视图，配角形象，服装细节，装备特写，高清品质",
                "expression_prompt": "表情表，多种情绪，配角表情，高清品质",
                "action_prompt": "动作表，各种姿势，配角动作，高清品质"
            },
            "monster": {
                "name": "怪物",
                "description": "独特的怪物角色",
                "front_prompt": "正面视图，怪物形象，独特设计，详细的身体特征，高清品质",
                "side_prompt": "侧面视图，怪物形象，动态姿态，身体细节，阴影效果，高清品质",
                "back_prompt": "背面视图，怪物形象，身体细节，特殊特征，高清品质",
                "expression_prompt": "表情表，多种情绪，怪物表情，高清品质",
                "action_prompt": "动作表，攻击姿势，怪物动作，高清品质"
            }
        }
    
    def _determine_design_type(self, character_info: Dict[str, Any]) -> str:
        """
        自动确定设计类型
        
        Args:
            character_info: 角色信息
            
        Returns:
            设计类型
        """
        description = character_info.get('description', '').lower()
        
        if any(keyword in description for keyword in ['英雄', '主角', '正义', '勇敢']):
            return 'hero'
        elif any(keyword in description for keyword in ['女主角', '女性', '公主', '女侠']):
            return 'heroine'
        elif any(keyword in description for keyword in ['反派', '邪恶', '坏人', '敌人']):
            return 'villain'
        elif any(keyword in description for keyword in ['怪物', '怪兽', '异形', '魔兽']):
            return 'monster'
        else:
            return 'support'
    
    def _generate_front_view(self, character_info: Dict[str, Any], template: Dict[str, str]) -> Optional[str]:
        """生成正面视图"""
        try:
            prompt = f"{character_info.get('name', '角色')}，{character_info.get('description', '')}，{template['front_prompt']}"
            image_path = self.jimeng_client.generate_character_image(
                prompt=prompt,
                size="1024x1024"
            )
            return image_path
        except Exception as e:
            logger.error(f"生成正面视图失败: {e}")
            return None
    
    def _generate_side_view(self, character_info: Dict[str, Any], template: Dict[str, str]) -> Optional[str]:
        """生成侧面视图"""
        try:
            prompt = f"{character_info.get('name', '角色')}，{character_info.get('description', '')}，{template['side_prompt']}"
            image_path = self.jimeng_client.generate_character_image(
                prompt=prompt,
                size="1024x1024"
            )
            return image_path
        except Exception as e:
            logger.error(f"生成侧面视图失败: {e}")
            return None
    
    def _generate_back_view(self, character_info: Dict[str, Any], template: Dict[str, str]) -> Optional[str]:
        """生成背面视图"""
        try:
            prompt = f"{character_info.get('name', '角色')}，{character_info.get('description', '')}，{template['back_prompt']}"
            image_path = self.jimeng_client.generate_character_image(
                prompt=prompt,
                size="1024x1024"
            )
            return image_path
        except Exception as e:
            logger.error(f"生成背面视图失败: {e}")
            return None
    
    def _generate_expression_sheet(self, character_info: Dict[str, Any], template: Dict[str, str]) -> Optional[str]:
        """生成表情表"""
        try:
            prompt = f"{character_info.get('name', '角色')}，{character_info.get('description', '')}，{template['expression_prompt']}"
            image_path = self.jimeng_client.generate_character_image(
                prompt=prompt,
                size="1024x1024"
            )
            return image_path
        except Exception as e:
            logger.error(f"生成表情表失败: {e}")
            return None
    
    def _generate_action_sheet(self, character_info: Dict[str, Any], template: Dict[str, str]) -> Optional[str]:
        """生成动作表"""
        try:
            prompt = f"{character_info.get('name', '角色')}，{character_info.get('description', '')}，{template['action_prompt']}"
            image_path = self.jimeng_client.generate_character_image(
                prompt=prompt,
                size="1024x1024"
            )
            return image_path
        except Exception as e:
            logger.error(f"生成动作表失败: {e}")
            return None
    
    def _generate_design_sheet(self, design: CharacterDesign, template: Dict[str, str]) -> Optional[str]:
        """生成设计表"""
        try:
            # 这里可以实现更复杂的设计表生成逻辑
            # 例如合并多个视图和信息到一个综合设计表
            prompt = f"角色设计表，{design.name}，{design.description}，包含正面、侧面、背面视图，详细的设计信息，高清品质"
            image_path = self.jimeng_client.generate_character_image(
                prompt=prompt,
                size="1024x1024"
            )
            return image_path
        except Exception as e:
            logger.error(f"生成设计表失败: {e}")
            return None
    
    def design_character(
        self,
        character_info: Dict[str, Any],
        design_type: Optional[str] = None,
        generate_sheet: bool = True,
        save_to_file: bool = False
    ) -> Optional[CharacterDesign]:
        """
        设计角色
        
        Args:
            character_info: 角色信息
            design_type: 设计类型
            generate_sheet: 是否生成表情表和动作表
            save_to_file: 是否保存到文件
            
        Returns:
            角色设计对象
        """
        try:
            # 生成角色ID
            character_id = character_info.get('id', f"char_{hash(str(character_info)) % 1000000}")
            character_name = character_info.get('name', '未知角色')
            character_description = character_info.get('description', '')
            
            # 确定设计类型
            if not design_type:
                design_type = self._determine_design_type(character_info)
            
            # 创建设计对象
            design = CharacterDesign(
                character_id=character_id,
                name=character_name,
                description=character_description,
                design_type=design_type
            )
            
            # 获取设计模板
            template = self.design_templates.get(design_type, self.design_templates["hero"])
            
            # 生成正面视图
            logger.info(f"生成角色正面视图: {design.name}")
            front_view = self._generate_front_view(character_info, template)
            if front_view:
                design.front_view_path = front_view
                design.reference_images.append(front_view)
            
            # 生成侧面视图
            logger.info(f"生成角色侧面视图: {design.name}")
            side_view = self._generate_side_view(character_info, template)
            if side_view:
                design.side_view_path = side_view
                design.reference_images.append(side_view)
            
            # 生成背面视图
            logger.info(f"生成角色背面视图: {design.name}")
            back_view = self._generate_back_view(character_info, template)
            if back_view:
                design.back_view_path = back_view
                design.reference_images.append(back_view)
            
            # 生成表情表
            if generate_sheet:
                logger.info(f"生成角色表情表: {design.name}")
                expression_sheet = self._generate_expression_sheet(character_info, template)
                if expression_sheet:
                    design.expression_sheet_path = expression_sheet
                    design.reference_images.append(expression_sheet)
                
                # 生成动作表
                logger.info(f"生成角色动作表: {design.name}")
                action_sheet = self._generate_action_sheet(character_info, template)
                if action_sheet:
                    design.action_sheet_path = action_sheet
                    design.reference_images.append(action_sheet)
                
                # 生成设计表
                logger.info(f"生成角色设计表: {design.name}")
                design_sheet = self._generate_design_sheet(design, template)
                if design_sheet:
                    design.design_sheet_path = design_sheet
            
            # 保存设计文件
            if save_to_file:
                design_file = os.path.join(self.designs_dir, f"{character_id}_design.json")
                if design.save(design_file):
                    logger.info(f"角色设计已保存: {design_file}")
            
            logger.info(f"角色设计完成: {design.name}")
            return design
            
        except Exception as e:
            logger.error(f"设计角色异常: {e}")
            return None
    
    def batch_design_characters(
        self,
        characters_info: List[Dict[str, Any]],
        design_types: Optional[List[str]] = None
    ) -> List[CharacterDesign]:
        """
        批量设计角色
        
        Args:
            characters_info: 角色信息列表
            design_types: 设计类型列表（与角色一一对应）
            
        Returns:
            角色设计列表
        """
        logger.info(f"批量设计角色: {len(characters_info)} 个")
        
        designs = []
        
        for i, char_info in enumerate(characters_info):
            # 获取设计类型
            if design_types and i < len(design_types):
                design_type = design_types[i]
            else:
                design_type = self._determine_design_type(char_info)
            
            logger.info(f"设计角色 {i+1}/{len(characters_info)}: {char_info.get('name', '未知角色')} ({design_type})")
            
            # 设计角色
            design = self.design_character(char_info, design_type, save_to_file=True)
            if design:
                designs.append(design)
            
            # 进度更新
            progress = (i + 1) / len(characters_info) * 100
            self.progress.update(f"批量设计角色 {i+1}/{len(characters_info)}", progress)
        
        logger.info(f"批量设计完成，成功设计 {len(designs)} 个角色")
        return designs
    
    def load_design(self, character_id: str) -> Optional[CharacterDesign]:
        """
        加载角色设计
        
        Args:
            character_id: 角色ID
            
        Returns:
            角色设计对象
        """
        design_file = os.path.join(self.designs_dir, f"{character_id}_design.json")
        return CharacterDesign.load(design_file)
    
    def list_designs(self) -> List[CharacterDesign]:
        """
        列出所有角色设计
        
        Returns:
            角色设计列表
        """
        designs = []
        
        for filename in os.listdir(self.designs_dir):
            if filename.endswith('_design.json'):
                file_path = os.path.join(self.designs_dir, filename)
                design = CharacterDesign.load(file_path)
                if design:
                    designs.append(design)
        
        return designs
    
    def update_design(self, design: CharacterDesign) -> bool:
        """
        更新角色设计
        
        Args:
            design: 角色设计对象
            
        Returns:
            是否更新成功
        """
        design_file = os.path.join(self.designs_dir, f"{design.character_id}_design.json")
        return design.save(design_file)
    
    def delete_design(self, character_id: str) -> bool:
        """
        删除角色设计
        
        Args:
            character_id: 角色ID
            
        Returns:
            是否删除成功
        """
        design_file = os.path.join(self.designs_dir, f"{character_id}_design.json")
        
        try:
            if os.path.exists(design_file):
                os.remove(design_file)
                logger.info(f"角色设计已删除: {character_id}")
                return True
            else:
                logger.warning(f"角色设计文件不存在: {design_file}")
                return False
        except Exception as e:
            logger.error(f"删除角色设计失败: {e}")
            return False