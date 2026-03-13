#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
角色数据库
提供角色管理、版本控制、搜索等功能
"""

import os
import json
import logging
import uuid
from typing import Dict, Any, List, Optional
from datetime import datetime
from pathlib import Path

from .character_template import (
    CharacterTemplate, Gender, AgeGroup, 
    PersonalityTrait, CharacterAppearance, CharacterVoice
)

logger = logging.getLogger(__name__)


class CharacterDatabase:
    """角色数据库"""
    
    def __init__(self, db_dir: str = './assets/characters'):
        """
        初始化角色数据库
        
        Args:
            db_dir: 数据库目录
        """
        self.db_dir = db_dir
        self.templates_dir = os.path.join(db_dir, 'templates')
        self.versions_dir = os.path.join(db_dir, 'versions')
        
        os.makedirs(self.templates_dir, exist_ok=True)
        os.makedirs(self.versions_dir, exist_ok=True)
        
        self._templates: Dict[str, CharacterTemplate] = {}
        self._template_versions: Dict[str, List[str]] = {}
        self._load_templates()
    
    def _load_templates(self) -> None:
        """加载所有模板"""
        if os.path.exists(self.templates_dir):
            for filename in os.listdir(self.templates_dir):
                if filename.endswith('.json'):
                    template_path = os.path.join(self.templates_dir, filename)
                    try:
                        with open(template_path, 'r', encoding='utf-8') as f:
                            data = json.load(f)
                            template = CharacterTemplate.from_dict(data)
                            self._templates[template.template_id] = template
                            
                            if template.parent_template_id:
                                parent_id = template.parent_template_id
                                if parent_id not in self._template_versions:
                                    self._template_versions[parent_id] = []
                                self._template_versions[parent_id].append(template.template_id)
                    except Exception as e:
                        logger.error(f"加载模板失败: {filename}, 错误: {e}")
    
    def _save_template(self, template: CharacterTemplate) -> None:
        """保存模板"""
        template_path = os.path.join(self.templates_dir, f'{template.template_id}.json')
        try:
            with open(template_path, 'w', encoding='utf-8') as f:
                json.dump(template.to_dict(), f, ensure_ascii=False, indent=2)
            self._templates[template.template_id] = template
            logger.info(f"模板保存成功: {template.name}")
        except Exception as e:
            logger.error(f"保存模板失败: {e}")
    
    def create_template(self, name: str, gender: Gender, 
                       age_group: AgeGroup, **kwargs) -> CharacterTemplate:
        """
        创建角色模板
        
        Args:
            name: 角色名称
            gender: 性别
            age_group: 年龄组
            **kwargs: 其他参数
            
        Returns:
            角色模板
        """
        template_id = str(uuid.uuid4())[:8]
        
        appearance = kwargs.get('appearance', CharacterAppearance())
        personality_traits = kwargs.get('personality_traits', [])
        
        template = CharacterTemplate(
            template_id=template_id,
            name=name,
            gender=gender,
            age_group=age_group,
            appearance=appearance,
            personality_traits=personality_traits,
            background_story=kwargs.get('background_story'),
            voice=kwargs.get('voice'),
            tags=kwargs.get('tags', []),
            parent_template_id=kwargs.get('parent_template_id'),
            is_public=kwargs.get('is_public', False)
        )
        
        self._save_template(template)
        return template
    
    def get_template(self, template_id: str) -> Optional[CharacterTemplate]:
        """
        获取模板
        
        Args:
            template_id: 模板ID
            
        Returns:
            角色模板
        """
        return self._templates.get(template_id)
    
    def update_template(self, template_id: str, **kwargs) -> Optional[CharacterTemplate]:
        """
        更新模板
        
        Args:
            template_id: 模板ID
            **kwargs: 要更新的字段
            
        Returns:
            更新后的模板
        """
        template = self.get_template(template_id)
        if not template:
            return None
        
        if 'name' in kwargs:
            template.name = kwargs['name']
        if 'gender' in kwargs:
            template.gender = kwargs['gender']
        if 'age_group' in kwargs:
            template.age_group = kwargs['age_group']
        if 'appearance' in kwargs:
            template.appearance = kwargs['appearance']
        if 'personality_traits' in kwargs:
            template.personality_traits = kwargs['personality_traits']
        if 'background_story' in kwargs:
            template.background_story = kwargs['background_story']
        if 'voice' in kwargs:
            template.voice = kwargs['voice']
        if 'tags' in kwargs:
            template.tags = kwargs['tags']
        if 'is_public' in kwargs:
            template.is_public = kwargs['is_public']
        
        template.updated_at = datetime.now().isoformat()
        self._save_template(template)
        
        return template
    
    def delete_template(self, template_id: str, 
                       delete_versions: bool = True) -> bool:
        """
        删除模板
        
        Args:
            template_id: 模板ID
            delete_versions: 是否删除版本
            
        Returns:
            是否成功
        """
        template = self.get_template(template_id)
        if not template:
            return False
        
        template_path = os.path.join(self.templates_dir, f'{template_id}.json')
        if os.path.exists(template_path):
            os.remove(template_path)
        
        del self._templates[template_id]
        
        if delete_versions and template_id in self._template_versions:
            for version_id in self._template_versions[template_id]:
                version_path = os.path.join(self.templates_dir, f'{version_id}.json')
                if os.path.exists(version_path):
                    os.remove(version_path)
                if version_id in self._templates:
                    del self._templates[version_id]
            del self._template_versions[template_id]
        
        logger.info(f"模板删除成功: {template.name}")
        return True
    
    def list_templates(self, include_public: bool = True,
                      include_private: bool = True) -> List[CharacterTemplate]:
        """
        列出模板
        
        Args:
            include_public: 包含公开模板
            include_private: 包含私有模板
            
        Returns:
            模板列表
        """
        templates = list(self._templates.values())
        
        if not include_public:
            templates = [t for t in templates if not t.is_public]
        if not include_private:
            templates = [t for t in templates if t.is_public]
        
        templates.sort(key=lambda x: x.updated_at, reverse=True)
        return templates
    
    def search_templates(self, query: str = '',
                        gender: Optional[Gender] = None,
                        age_group: Optional[AgeGroup] = None,
                        personality_traits: Optional[List[PersonalityTrait]] = None,
                        tags: Optional[List[str]] = None) -> List[CharacterTemplate]:
        """
        搜索模板
        
        Args:
            query: 搜索关键词
            gender: 性别过滤
            age_group: 年龄组过滤
            personality_traits: 性格特征过滤
            tags: 标签过滤
            
        Returns:
            匹配的模板列表
        """
        results = list(self._templates.values())
        
        if query:
            query_lower = query.lower()
            results = [
                t for t in results
                if query_lower in t.name.lower()
                or (t.background_story and query_lower in t.background_story.lower())
                or any(query_lower in tag.lower() for tag in t.tags)
            ]
        
        if gender:
            results = [t for t in results if t.gender == gender]
        
        if age_group:
            results = [t for t in results if t.age_group == age_group]
        
        if personality_traits:
            results = [
                t for t in results
                if any(pt in t.personality_traits for pt in personality_traits)
            ]
        
        if tags:
            results = [
                t for t in results
                if any(tag in t.tags for tag in tags)
            ]
        
        results.sort(key=lambda x: x.updated_at, reverse=True)
        return results
    
    def get_versions(self, template_id: str) -> List[CharacterTemplate]:
        """
        获取模板的所有版本
        
        Args:
            template_id: 模板ID
            
        Returns:
            版本列表
        """
        if template_id not in self._template_versions:
            return []
        
        versions = []
        for version_id in self._template_versions[template_id]:
            version = self.get_template(version_id)
            if version:
                versions.append(version)
        
        versions.sort(key=lambda x: x.version, reverse=True)
        return versions
    
    def create_version(self, template_id: str) -> Optional[CharacterTemplate]:
        """
        创建新版本
        
        Args:
            template_id: 模板ID
            
        Returns:
            新版本模板
        """
        template = self.get_template(template_id)
        if not template:
            return None
        
        new_version = template.create_new_version()
        self._save_template(new_version)
        
        if template_id not in self._template_versions:
            self._template_versions[template_id] = []
        self._template_versions[template_id].append(new_version.template_id)
        
        return new_version
    
    def get_stats(self) -> Dict[str, Any]:
        """
        获取数据库统计
        
        Returns:
            统计信息
        """
        public_count = sum(1 for t in self._templates.values() if t.is_public)
        private_count = len(self._templates) - public_count
        
        gender_stats = {}
        for template in self._templates.values():
            gender = template.gender.value
            gender_stats[gender] = gender_stats.get(gender, 0) + 1
        
        return {
            'total_templates': len(self._templates),
            'public_templates': public_count,
            'private_templates': private_count,
            'gender_distribution': gender_stats
        }
