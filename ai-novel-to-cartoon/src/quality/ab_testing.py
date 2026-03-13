#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
A/B测试管理器
提供A/B测试功能
"""

import os
import json
import logging
import random
from typing import Dict, Any, List, Optional
from dataclasses import dataclass, asdict
from datetime import datetime
from enum import Enum

logger = logging.getLogger(__name__)


class TestStatus(Enum):
    """测试状态枚举"""
    DRAFT = 'draft'
    RUNNING = 'running'
    PAUSED = 'paused'
    COMPLETED = 'completed'
    CANCELLED = 'cancelled'


@dataclass
class TestVariant:
    """测试变体"""
    variant_id: str
    name: str
    description: Optional[str]
    config: Dict[str, Any]
    impression_count: int = 0
    conversion_count: int = 0
    
    @property
    def conversion_rate(self) -> float:
        """转化率"""
        if self.impression_count == 0:
            return 0.0
        return self.conversion_count / self.impression_count
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            'variant_id': self.variant_id,
            'name': self.name,
            'description': self.description,
            'config': self.config,
            'impression_count': self.impression_count,
            'conversion_count': self.conversion_count
        }


@dataclass
class ABTest:
    """A/B测试"""
    test_id: str
    name: str
    description: Optional[str]
    variants: List[TestVariant]
    status: TestStatus
    created_at: str
    started_at: Optional[str] = None
    ended_at: Optional[str] = None
    winner_variant_id: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            'test_id': self.test_id,
            'name': self.name,
            'description': self.description,
            'variants': [v.to_dict() for v in self.variants],
            'status': self.status.value,
            'created_at': self.created_at,
            'started_at': self.started_at,
            'ended_at': self.ended_at,
            'winner_variant_id': self.winner_variant_id
        }


class ABTestingManager:
    """A/B测试管理器"""
    
    def __init__(self, tests_dir: str = './assets/ab_tests'):
        """
        初始化A/B测试管理器
        
        Args:
            tests_dir: 测试保存目录
        """
        self.tests_dir = tests_dir
        os.makedirs(tests_dir, exist_ok=True)
        self._tests: Dict[str, ABTest] = {}
        self._load_tests()
    
    def _load_tests(self) -> None:
        """加载测试"""
        if os.path.exists(self.tests_dir):
            for filename in os.listdir(self.tests_dir):
                if filename.endswith('.json'):
                    test_path = os.path.join(self.tests_dir, filename)
                    try:
                        with open(test_path, 'r', encoding='utf-8') as f:
                            data = json.load(f)
                            test = self._dict_to_test(data)
                            self._tests[test.test_id] = test
                    except Exception as e:
                        logger.error(f"加载测试失败: {filename}, 错误: {e}")
    
    def _dict_to_test(self, data: Dict[str, Any]) -> ABTest:
        """字典转换为测试"""
        variants = []
        for variant_data in data.get('variants', []):
            variant = TestVariant(
                variant_id=variant_data['variant_id'],
                name=variant_data['name'],
                description=variant_data.get('description'),
                config=variant_data.get('config', {}),
                impression_count=variant_data.get('impression_count', 0),
                conversion_count=variant_data.get('conversion_count', 0)
            )
            variants.append(variant)
        
        return ABTest(
            test_id=data['test_id'],
            name=data['name'],
            description=data.get('description'),
            variants=variants,
            status=TestStatus(data['status']),
            created_at=data['created_at'],
            started_at=data.get('started_at'),
            ended_at=data.get('ended_at'),
            winner_variant_id=data.get('winner_variant_id')
        )
    
    def _save_test(self, test: ABTest) -> None:
        """保存测试"""
        test_path = os.path.join(self.tests_dir, f'{test.test_id}.json')
        try:
            with open(test_path, 'w', encoding='utf-8') as f:
                json.dump(test.to_dict(), f, ensure_ascii=False, indent=2)
            self._tests[test.test_id] = test
            logger.info(f"A/B测试保存成功: {test.name}")
        except Exception as e:
            logger.error(f"保存A/B测试失败: {e}")
    
    def create_test(self, name: str, variants_config: List[Dict[str, Any]],
                   description: Optional[str] = None) -> ABTest:
        """
        创建A/B测试
        
        Args:
            name: 测试名称
            variants_config: 变体配置列表
            description: 测试描述
            
        Returns:
            A/B测试对象
        """
        import uuid
        
        test_id = str(uuid.uuid4())[:8]
        
        variants = []
        for i, config in enumerate(variants_config):
            variant = TestVariant(
                variant_id=f"{test_id}_v{i}",
                name=config.get('name', f"Variant {i+1}"),
                description=config.get('description'),
                config=config.get('config', {})
            )
            variants.append(variant)
        
        test = ABTest(
            test_id=test_id,
            name=name,
            description=description,
            variants=variants,
            status=TestStatus.DRAFT,
            created_at=datetime.now().isoformat()
        )
        
        self._save_test(test)
        return test
    
    def start_test(self, test_id: str) -> bool:
        """
        开始测试
        
        Args:
            test_id: 测试ID
            
        Returns:
            是否成功
        """
        test = self._tests.get(test_id)
        if not test or test.status != TestStatus.DRAFT:
            return False
        
        test.status = TestStatus.RUNNING
        test.started_at = datetime.now().isoformat()
        self._save_test(test)
        logger.info(f"A/B测试已启动: {test.name}")
        return True
    
    def pause_test(self, test_id: str) -> bool:
        """
        暂停测试
        
        Args:
            test_id: 测试ID
            
        Returns:
            是否成功
        """
        test = self._tests.get(test_id)
        if not test or test.status != TestStatus.RUNNING:
            return False
        
        test.status = TestStatus.PAUSED
        self._save_test(test)
        logger.info(f"A/B测试已暂停: {test.name}")
        return True
    
    def stop_test(self, test_id: str, 
                  select_winner: bool = True) -> Optional[TestVariant]:
        """
        停止测试
        
        Args:
            test_id: 测试ID
            select_winner: 是否自动选择胜者
            
        Returns:
            获胜变体（如果选择）
        """
        test = self._tests.get(test_id)
        if not test or test.status not in [TestStatus.RUNNING, TestStatus.PAUSED]:
            return None
        
        test.status = TestStatus.COMPLETED
        test.ended_at = datetime.now().isoformat()
        
        winner = None
        if select_winner and test.variants:
            winner = max(test.variants, key=lambda v: v.conversion_rate)
            test.winner_variant_id = winner.variant_id
        
        self._save_test(test)
        logger.info(f"A/B测试已完成: {test.name}")
        return winner
    
    def assign_variant(self, test_id: str) -> Optional[TestVariant]:
        """
        分配变体
        
        Args:
            test_id: 测试ID
            
        Returns:
            分配的变体
        """
        test = self._tests.get(test_id)
        if not test or test.status != TestStatus.RUNNING:
            return None
        
        variant = random.choice(test.variants)
        variant.impression_count += 1
        self._save_test(test)
        
        return variant
    
    def record_conversion(self, test_id: str, 
                         variant_id: str) -> bool:
        """
        记录转化
        
        Args:
            test_id: 测试ID
            variant_id: 变体ID
            
        Returns:
            是否成功
        """
        test = self._tests.get(test_id)
        if not test:
            return False
        
        for variant in test.variants:
            if variant.variant_id == variant_id:
                variant.conversion_count += 1
                self._save_test(test)
                return True
        
        return False
    
    def get_test(self, test_id: str) -> Optional[ABTest]:
        """
        获取测试
        
        Args:
            test_id: 测试ID
            
        Returns:
            A/B测试对象
        """
        return self._tests.get(test_id)
    
    def list_tests(self, status_filter: Optional[TestStatus] = None) -> List[ABTest]:
        """
        列出测试
        
        Args:
            status_filter: 状态过滤
            
        Returns:
            测试列表
        """
        tests = list(self._tests.values())
        
        if status_filter:
            tests = [t for t in tests if t.status == status_filter]
        
        tests.sort(key=lambda x: x.created_at, reverse=True)
        return tests
    
    def get_test_results(self, test_id: str) -> Optional[Dict[str, Any]]:
        """
        获取测试结果
        
        Args:
            test_id: 测试ID
            
        Returns:
            测试结果
        """
        test = self._tests.get(test_id)
        if not test:
            return None
        
        total_impressions = sum(v.impression_count for v in test.variants)
        total_conversions = sum(v.conversion_count for v in test.variants)
        
        variant_results = []
        for variant in test.variants:
            variant_results.append({
                'variant_id': variant.variant_id,
                'name': variant.name,
                'impressions': variant.impression_count,
                'conversions': variant.conversion_count,
                'conversion_rate': round(variant.conversion_rate * 100, 2)
            })
        
        return {
            'test_id': test.test_id,
            'name': test.name,
            'status': test.status.value,
            'total_impressions': total_impressions,
            'total_conversions': total_conversions,
            'overall_conversion_rate': round((total_conversions / total_impressions * 100) if total_impressions > 0 else 0, 2),
            'variants': variant_results,
            'winner_variant_id': test.winner_variant_id
        }
