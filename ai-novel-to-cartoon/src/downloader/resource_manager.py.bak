#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
资源管理器
提供资源管理、权限管理等功能
"""

import os
import json
import logging
import hashlib
from pathlib import Path
from typing import Dict, Any, List, Optional, Set
from dataclasses import dataclass, asdict
from datetime import datetime
from enum import Enum

logger = logging.getLogger(__name__)


class ResourceType(Enum):
    """资源类型枚举"""
    VIDEO = 'video'
    AUDIO = 'audio'
    IMAGE = 'image'
    SUBTITLE = 'subtitle'
    PROJECT = 'project'
    OTHER = 'other'


class AccessLevel(Enum):
    """访问权限级别枚举"""
    PRIVATE = 'private'
    INTERNAL = 'internal'
    PUBLIC = 'public'


@dataclass
class Resource:
    """资源数据类"""
    resource_id: str
    name: str
    type: ResourceType
    file_path: str
    file_size: int
    md5_hash: Optional[str]
    access_level: AccessLevel
    created_at: str
    updated_at: str
    tags: List[str]
    description: Optional[str] = None
    thumbnail_path: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        data = asdict(self)
        data['type'] = self.type.value
        data['access_level'] = self.access_level.value
        return data


class ResourceManager:
    """资源管理器"""
    
    def __init__(self, resources_dir: str = './assets/resources'):
        """
        初始化资源管理器
        
        Args:
            resources_dir: 资源目录
        """
        self.resources_dir = resources_dir
        os.makedirs(resources_dir, exist_ok=True)
        self.resources: Dict[str, Resource] = {}
        self.index_file = os.path.join(resources_dir, 'resource_index.json')
        self._load_index()
    
    def _load_index(self):
        """加载资源索引"""
        if os.path.exists(self.index_file):
            try:
                with open(self.index_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    for resource_data in data:
                        resource = Resource(
                            resource_id=resource_data['resource_id'],
                            name=resource_data['name'],
                            type=ResourceType(resource_data['type']),
                            file_path=resource_data['file_path'],
                            file_size=resource_data['file_size'],
                            md5_hash=resource_data.get('md5_hash'),
                            access_level=AccessLevel(resource_data['access_level']),
                            created_at=resource_data['created_at'],
                            updated_at=resource_data['updated_at'],
                            tags=resource_data.get('tags', []),
                            description=resource_data.get('description'),
                            thumbnail_path=resource_data.get('thumbnail_path')
                        )
                        self.resources[resource.resource_id] = resource
            except Exception as e:
                logger.error(f"加载资源索引失败: {e}")
    
    def _save_index(self):
        """保存资源索引"""
        try:
            data = [resource.to_dict() for resource in self.resources.values()]
            with open(self.index_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            logger.error(f"保存资源索引失败: {e}")
    
    def _compute_md5(self, file_path: str) -> Optional[str]:
        """计算文件MD5"""
        try:
            hash_md5 = hashlib.md5()
            with open(file_path, "rb") as f:
                for chunk in iter(lambda: f.read(4096), b""):
                    hash_md5.update(chunk)
            return hash_md5.hexdigest()
        except Exception as e:
            logger.error(f"计算MD5失败: {e}")
            return None
    
    def _guess_resource_type(self, file_path: str) -> ResourceType:
        """根据文件扩展名猜测资源类型"""
        ext = os.path.splitext(file_path)[1].lower()
        
        video_exts = {'.mp4', '.webm', '.mkv', '.avi', '.mov', '.flv'}
        audio_exts = {'.mp3', '.wav', '.ogg', '.flac', '.aac', '.m4a'}
        image_exts = {'.jpg', '.jpeg', '.png', '.gif', '.bmp', '.webp'}
        subtitle_exts = {'.srt', '.vtt', '.ass', '.ssa'}
        
        if ext in video_exts:
            return ResourceType.VIDEO
        elif ext in audio_exts:
            return ResourceType.AUDIO
        elif ext in image_exts:
            return ResourceType.IMAGE
        elif ext in subtitle_exts:
            return ResourceType.SUBTITLE
        else:
            return ResourceType.OTHER
    
    def add_resource(self, file_path: str, name: Optional[str] = None,
                    resource_type: Optional[ResourceType] = None,
                    access_level: AccessLevel = AccessLevel.PRIVATE,
                    tags: Optional[List[str]] = None,
                    description: Optional[str] = None,
                    compute_hash: bool = True) -> Optional[Resource]:
        """
        添加资源
        
        Args:
            file_path: 文件路径
            name: 资源名称
            resource_type: 资源类型
            access_level: 访问级别
            tags: 标签列表
            description: 描述
            compute_hash: 是否计算MD5哈希
            
        Returns:
            资源对象
        """
        import uuid
        
        if not os.path.exists(file_path):
            logger.error(f"文件不存在: {file_path}")
            return None
        
        resource_id = str(uuid.uuid4())[:8]
        
        if not name:
            name = os.path.basename(file_path)
        
        if not resource_type:
            resource_type = self._guess_resource_type(file_path)
        
        file_size = os.path.getsize(file_path)
        md5_hash = self._compute_md5(file_path) if compute_hash else None
        
        resource = Resource(
            resource_id=resource_id,
            name=name,
            type=resource_type,
            file_path=file_path,
            file_size=file_size,
            md5_hash=md5_hash,
            access_level=access_level,
            created_at=datetime.now().isoformat(),
            updated_at=datetime.now().isoformat(),
            tags=tags or [],
            description=description
        )
        
        self.resources[resource_id] = resource
        self._save_index()
        
        logger.info(f"添加资源: {name}")
        return resource
    
    def get_resource(self, resource_id: str) -> Optional[Resource]:
        """
        获取资源
        
        Args:
            resource_id: 资源ID
            
        Returns:
            资源对象
        """
        return self.resources.get(resource_id)
    
    def update_resource(self, resource_id: str, **kwargs) -> bool:
        """
        更新资源
        
        Args:
            resource_id: 资源ID
            **kwargs: 要更新的字段
            
        Returns:
            是否成功
        """
        if resource_id not in self.resources:
            return False
        
        resource = self.resources[resource_id]
        
        updatable_fields = ['name', 'description', 'thumbnail_path']
        for field in updatable_fields:
            if field in kwargs:
                setattr(resource, field, kwargs[field])
        
        if 'tags' in kwargs:
            resource.tags = kwargs['tags']
        
        if 'access_level' in kwargs:
            resource.access_level = kwargs['access_level']
        
        resource.updated_at = datetime.now().isoformat()
        self._save_index()
        
        logger.info(f"更新资源: {resource.name}")
        return True
    
    def delete_resource(self, resource_id: str, delete_file: bool = False) -> bool:
        """
        删除资源
        
        Args:
            resource_id: 资源ID
            delete_file: 是否删除物理文件
            
        Returns:
            是否成功
        """
        if resource_id not in self.resources:
            return False
        
        resource = self.resources[resource_id]
        
        if delete_file and os.path.exists(resource.file_path):
            try:
                os.remove(resource.file_path)
            except Exception as e:
                logger.error(f"删除文件失败: {e}")
        
        del self.resources[resource_id]
        self._save_index()
        
        logger.info(f"删除资源: {resource.name}")
        return True
    
    def search_resources(self, query: str = '', 
                       resource_type: Optional[ResourceType] = None,
                       tags: Optional[List[str]] = None) -> List[Resource]:
        """
        搜索资源
        
        Args:
            query: 搜索关键词
            resource_type: 资源类型过滤
            tags: 标签过滤
            
        Returns:
            资源列表
        """
        results = list(self.resources.values())
        
        if resource_type:
            results = [r for r in results if r.type == resource_type]
        
        if tags:
            results = [r for r in results if any(tag in r.tags for tag in tags)]
        
        if query:
            query_lower = query.lower()
            results = [
                r for r in results
                if query_lower in r.name.lower()
                or (r.description and query_lower in r.description.lower())
                or any(query_lower in tag.lower() for tag in r.tags)
            ]
        
        results.sort(key=lambda x: x.updated_at, reverse=True)
        return results
    
    def get_storage_stats(self) -> Dict[str, Any]:
        """
        获取存储统计
        
        Returns:
            统计信息字典
        """
        stats = {
            'total_count': len(self.resources),
            'total_size': 0,
            'by_type': {}
        }
        
        for resource in self.resources.values():
            stats['total_size'] += resource.file_size
            
            type_name = resource.type.value
            if type_name not in stats['by_type']:
                stats['by_type'][type_name] = {'count': 0, 'size': 0}
            stats['by_type'][type_name]['count'] += 1
            stats['by_type'][type_name]['size'] += resource.file_size
        
        return stats
    
    def list_all_tags(self) -> Set[str]:
        """
        列出所有标签
        
        Returns:
            标签集合
        """
        all_tags = set()
        for resource in self.resources.values():
            all_tags.update(resource.tags)
        return all_tags
