
"""
角色模板库
提供预设角色模板、模板导入导出、评分系统
"""

import os
import json
import logging
from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime
from pathlib import Path
import uuid

from .character_template import (
    CharacterTemplate, Gender, AgeGroup, 
    PersonalityTrait, CharacterAppearance, CharacterVoice
)

logger = logging.getLogger(__name__)


class TemplateCategory(Enum):
    """模板分类"""
    HERO = "hero"
    HEROINE = "heroine"
    VILLAIN = "villain"
    SIDEKICK = "sidekick"
    MENTOR = "mentor"
    COMIC_RELIEF = "comic_relief"
    ANTAGONIST = "antagonist"
    SUPPORTING = "supporting"
    CUSTOM = "custom"


@dataclass
class TemplateRating:
    """模板评分"""
    rating_id: str
    template_id: str
    user_id: str
    score: float
    comment: str = None
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())


@dataclass
class PresetTemplate:
    """预设模板"""
    preset_id: str
    name: str
    category: TemplateCategory
    template: CharacterTemplate
    description: str
    popularity: int = 0
    usage_count: int = 0
    average_rating: float = 0.0
    ratings: list = field(default_factory=list)
    tags: list = field(default_factory=list)
    is_active: bool = True
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    
    def to_dict(self):
        """转换为字典"""
        return {
            'preset_id': self.preset_id,
            'name': self.name,
            'category': self.category.value,
            'template': self.template.to_dict(),
            'description': self.description,
            'popularity': self.popularity,
            'usage_count': self.usage_count,
            'average_rating': self.average_rating,
            'ratings': [
                {
                    'rating_id': r.rating_id,
                    'template_id': r.template_id,
                    'user_id': r.user_id,
                    'score': r.score,
                    'comment': r.comment,
                    'created_at': r.created_at
                }
                for r in self.ratings
            ],
            'tags': self.tags,
            'is_active': self.is_active,
            'created_at': self.created_at
        }


class TemplateLibrary:
    """角色模板库"""
    
    def __init__(self, library_dir='./assets/character_templates'):
        """
        初始化模板库
        
        Args:
            library_dir: 模板库目录
        """
        self.library_dir = Path(library_dir)
        self.presets_dir = self.library_dir / 'presets'
        self.exports_dir = self.library_dir / 'exports'
        self.imports_dir = self.library_dir / 'imports'
        
        for directory in [self.library_dir, self.presets_dir, self.exports_dir, self.imports_dir]:
            directory.mkdir(parents=True, exist_ok=True)
        
        self._presets = {}
        self._load_presets()
        self._init_default_presets()
    
    def _load_presets(self):
        """加载预设模板"""
        for filename in self.presets_dir.glob('*.json'):
            try:
                with open(filename, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    preset = self._dict_to_preset(data)
                    self._presets[preset.preset_id] = preset
            except Exception as e:
                logger.error(f"加载预设模板失败: {filename}, 错误: {e}")
    
    def _dict_to_preset(self, data):
        """从字典创建预设模板"""
        template = CharacterTemplate.from_dict(data['template'])
        ratings = []
        
        for rating_data in data.get('ratings', []):
            ratings.append(TemplateRating(
                rating_id=rating_data['rating_id'],
                template_id=rating_data['template_id'],
                user_id=rating_data['user_id'],
                score=rating_data['score'],
                comment=rating_data.get('comment'),
                created_at=rating_data['created_at']
            ))
        
        return PresetTemplate(
            preset_id=data['preset_id'],
            name=data['name'],
            category=TemplateCategory(data['category']),
            template=template,
            description=data.get('description', ''),
            popularity=data.get('popularity', 0),
            usage_count=data.get('usage_count', 0),
            average_rating=data.get('average_rating', 0.0),
            ratings=ratings,
            tags=data.get('tags', []),
            is_active=data.get('is_active', True),
            created_at=data.get('created_at', datetime.now().isoformat())
        )
    
    def _save_preset(self, preset):
        """保存预设模板"""
        filepath = self.presets_dir / f'{preset.preset_id}.json'
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(preset.to_dict(), f, ensure_ascii=False, indent=2)
            self._presets[preset.preset_id] = preset
            logger.info(f"预设模板保存成功: {preset.name}")
        except Exception as e:
            logger.error(f"保存预设模板失败: {e}")
    
    def _init_default_presets(self):
        """初始化默认预设模板"""
        if not self._presets:
            logger.info("创建默认预设模板...")
            
            # 英雄模板
            hero_appearance = CharacterAppearance(
                hair_color='#3B3B3B',
                hair_style='spiky',
                eye_color='#4169E1',
                skin_tone='#F5DEB3',
                height=175,
                body_type='athletic',
                clothing_style='fantasy_hero'
            )
            
            hero_template = CharacterTemplate(
                template_id='hero_default',
                name='勇者',
                gender=Gender.MALE,
                age_group=AgeGroup.YOUNG_ADULT,
                appearance=hero_appearance,
                personality_traits=[PersonalityTrait.BRAVE, PersonalityTrait.KIND],
                background_story='一位勇敢的冒险者，为了正义而战。',
                tags=['hero', 'brave', 'adventurer']
            )
            
            hero_preset = PresetTemplate(
                preset_id='preset_hero_001',
                name='经典勇者',
                category=TemplateCategory.HERO,
                template=hero_template,
                description='标准的勇者角色模板，适合各种冒险故事。',
                tags=['hero', 'classic', 'adventure']
            )
            
            self._save_preset(hero_preset)
            
            # 女主角模板
            heroine_appearance = CharacterAppearance(
                hair_color='#8B4513',
                hair_style='long_wavy',
                eye_color='#228B22',
                skin_tone='#FFDAB9',
                height=165,
                body_type='slender',
                clothing_style='elegant'
            )
            
            heroine_template = CharacterTemplate(
                template_id='heroine_default',
                name='女主角',
                gender=Gender.FEMALE,
                age_group=AgeGroup.YOUNG_ADULT,
                appearance=heroine_appearance,
                personality_traits=[PersonalityTrait.SMART, PersonalityTrait.CALM],
                background_story='一位聪明冷静的女性，是团队的智囊。',
                tags=['heroine', 'smart', 'calm']
            )
            
            heroine_preset = PresetTemplate(
                preset_id='preset_heroine_001',
                name='优雅女主',
                category=TemplateCategory.HEROINE,
                template=heroine_template,
                description='优雅智慧的女主角模板。',
                tags=['heroine', 'elegant', 'intelligent']
            )
            
            self._save_preset(heroine_preset)
            logger.info("默认预设模板创建完成")
    
    def get_preset(self, preset_id):
        """获取预设模板"""
        return self._presets.get(preset_id)
    
    def list_presets(self, category=None, include_inactive=False):
        """列出预设模板"""
        presets = list(self._presets.values())
        
        if not include_inactive:
            presets = [p for p in presets if p.is_active]
        
        if category:
            presets = [p for p in presets if p.category == category]
        
        presets.sort(key=lambda x: (x.popularity, x.usage_count), reverse=True)
        return presets
    
    def create_template_from_preset(self, preset_id, custom_name=None):
        """从预设创建角色模板"""
        preset = self.get_preset(preset_id)
        if not preset:
            return None
        
        preset.usage_count += 1
        preset.popularity += 1
        self._save_preset(preset)
        
        new_template = CharacterTemplate(
            template_id=str(uuid.uuid4())[:8],
            name=custom_name or preset.name,
            gender=preset.template.gender,
            age_group=preset.template.age_group,
            appearance=CharacterAppearance(**preset.template.appearance.__dict__),
            personality_traits=preset.template.personality_traits.copy(),
            background_story=preset.template.background_story,
            voice=CharacterVoice(**preset.template.voice.__dict__) if preset.template.voice else None,
            tags=preset.template.tags.copy(),
            parent_template_id=preset.template.template_id
        )
        
        return new_template
    
    def export_template(self, template, export_dir=None):
        """导出角色模板"""
        export_path = Path(export_dir) if export_dir else self.exports_dir
        export_path.mkdir(parents=True, exist_ok=True)
        
        filename = f"{template.name.replace(' ', '_')}_{template.template_id}.json"
        filepath = export_path / filename
        
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(template.to_dict(), f, ensure_ascii=False, indent=2)
            logger.info(f"模板导出成功: {filepath}")
            return str(filepath)
        except Exception as e:
            logger.error(f"模板导出失败: {e}")
            return None
    
    def import_template(self, filepath):
        """导入角色模板"""
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
                template = CharacterTemplate.from_dict(data)
                template.template_id = str(uuid.uuid4())[:8]
                logger.info(f"模板导入成功: {template.name}")
                return template
        except Exception as e:
            logger.error(f"模板导入失败: {e}")
            return None
    
    def rate_template(self, preset_id, user_id, score, comment=None):
        """给模板评分"""
        preset = self.get_preset(preset_id)
        if not preset:
            return None
        
        rating = TemplateRating(
            rating_id=str(uuid.uuid4())[:8],
            template_id=preset_id,
            user_id=user_id,
            score=max(0.0, min(5.0, score)),
            comment=comment
        )
        
        preset.ratings.append(rating)
        
        total_score = sum(r.score for r in preset.ratings)
        preset.average_rating = total_score / len(preset.ratings)
        
        self._save_preset(preset)
        return rating
    
    def get_popular_presets(self, limit=10):
        """获取受欢迎的预设"""
        presets = self.list_presets()
        presets.sort(key=lambda x: (x.popularity, x.average_rating), reverse=True)
        return presets[:limit]
    
    def search_presets(self, query='', category=None, tags=None, min_rating=0.0):
        """搜索预设模板"""
        results = self.list_presets(category=category)
        
        if query:
            query_lower = query.lower()
            results = [
                p for p in results
                if query_lower in p.name.lower()
                or query_lower in p.description.lower()
                or any(query_lower in tag.lower() for tag in p.tags)
            ]
        
        if tags:
            results = [
                p for p in results
                if any(tag in p.tags for tag in tags)
            ]
        
        if min_rating > 0:
            results = [p for p in results if p.average_rating >= min_rating]
        
        return results

