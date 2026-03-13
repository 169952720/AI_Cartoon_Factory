#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
角色模板
提供角色模板定义、特征继承等功能
"""

import os
import json
import logging
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, field, asdict
from datetime import datetime
from enum import Enum

logger = logging.getLogger(__name__)


class Gender(Enum):
    """性别枚举"""
    MALE = 'male'
    FEMALE = 'female'
    OTHER = 'other'
    UNKNOWN = 'unknown'


class AgeGroup(Enum):
    """年龄组枚举"""
    CHILD = 'child'
    TEEN = 'teen'
    YOUNG_ADULT = 'young_adult'
    ADULT = 'adult'
    SENIOR = 'senior'


class PersonalityTrait(Enum):
    """性格特征枚举"""
    BRAVE = 'brave'
    SHY = 'shy'
    SMART = 'smart'
    FUNNY = 'funny'
    KIND = 'kind'
    STRICT = 'strict'
    MYSTERIOUS = 'mysterious'
    ENERGETIC = 'energetic'
    CALM = 'calm'


@dataclass
class CharacterAppearance:
    """角色外观"""
    hair_color: Optional[str] = None
    hair_style: Optional[str] = None
    eye_color: Optional[str] = None
    skin_tone: Optional[str] = None
    height: Optional[int] = None
    body_type: Optional[str] = None
    clothing_style: Optional[str] = None
    distinctive_features: List[str] = field(default_factory=list)
    avatar_path: Optional[str] = None


@dataclass
class CharacterVoice:
    """角色声音"""
    pitch: Optional[float] = None
    speed: Optional[float] = None
    tone: Optional[str] = None
    accent: Optional[str] = None
    voice_sample_path: Optional[str] = None


@dataclass
class CharacterTemplate:
    """角色模板"""
    template_id: str
    name: str
    gender: Gender
    age_group: AgeGroup
    appearance: CharacterAppearance
    personality_traits: List[PersonalityTrait]
    background_story: Optional[str] = None
    voice: Optional[CharacterVoice] = None
    tags: List[str] = field(default_factory=list)
    parent_template_id: Optional[str] = None
    version: int = 1
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())
    updated_at: str = field(default_factory=lambda: datetime.now().isoformat())
    is_public: bool = False
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        data = asdict(self)
        data['gender'] = self.gender.value
        data['age_group'] = self.age_group.value
        data['personality_traits'] = [t.value for t in self.personality_traits]
        return data
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'CharacterTemplate':
        """从字典创建"""
        appearance = CharacterAppearance(**data.get('appearance', {}))
        voice_data = data.get('voice')
        voice = CharacterVoice(**voice_data) if voice_data else None
        
        return cls(
            template_id=data['template_id'],
            name=data['name'],
            gender=Gender(data['gender']),
            age_group=AgeGroup(data['age_group']),
            appearance=appearance,
            personality_traits=[PersonalityTrait(t) for t in data.get('personality_traits', [])],
            background_story=data.get('background_story'),
            voice=voice,
            tags=data.get('tags', []),
            parent_template_id=data.get('parent_template_id'),
            version=data.get('version', 1),
            created_at=data.get('created_at', datetime.now().isoformat()),
            updated_at=data.get('updated_at', datetime.now().isoformat()),
            is_public=data.get('is_public', False)
        )
    
    def inherit_from(self, parent: 'CharacterTemplate') -> None:
        """
        从父模板继承特征
        
        Args:
            parent: 父模板
        """
        self.parent_template_id = parent.template_id
        
        if not self.appearance.hair_color and parent.appearance.hair_color:
            self.appearance.hair_color = parent.appearance.hair_color
        if not self.appearance.eye_color and parent.appearance.eye_color:
            self.appearance.eye_color = parent.appearance.eye_color
        
        if not self.personality_traits and parent.personality_traits:
            self.personality_traits = parent.personality_traits.copy()
        
        if not self.voice and parent.voice:
            self.voice = CharacterVoice(
                pitch=parent.voice.pitch,
                speed=parent.voice.speed,
                tone=parent.voice.tone,
                accent=parent.voice.accent
            )
    
    def create_new_version(self) -> 'CharacterTemplate':
        """
        创建新版本
        
        Returns:
            新版本模板
        """
        import uuid
        new_template = CharacterTemplate(
            template_id=f"{self.template_id}_v{self.version + 1}",
            name=self.name,
            gender=self.gender,
            age_group=self.age_group,
            appearance=CharacterAppearance(**asdict(self.appearance)),
            personality_traits=self.personality_traits.copy(),
            background_story=self.background_story,
            voice=CharacterVoice(**asdict(self.voice)) if self.voice else None,
            tags=self.tags.copy(),
            parent_template_id=self.template_id,
            version=self.version + 1
        )
        return new_template
