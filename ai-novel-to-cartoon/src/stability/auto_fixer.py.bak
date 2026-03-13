#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
自动修复系统
提供常见问题的自动检测和修复功能
"""

import os
import sys
import json
import logging
import shutil
from pathlib import Path
from typing import Dict, Any, List, Optional

logger = logging.getLogger(__name__)


class AutoFixer:
    """自动修复器"""
    
    def __init__(self, config_dir: str = './config'):
        """
        初始化自动修复器
        
        Args:
            config_dir: 配置目录
        """
        self.config_dir = config_dir
        os.makedirs(config_dir, exist_ok=True)
        self.fix_history_file = os.path.join(config_dir, 'fix_history.json')
        self.fix_history = self._load_fix_history()
    
    def _load_fix_history(self) -> List[Dict[str, Any]]:
        """加载修复历史"""
        try:
            if os.path.exists(self.fix_history_file):
                with open(self.fix_history_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
        except Exception as e:
            logger.error(f"加载修复历史失败: {e}")
        
        return []
    
    def _save_fix_history(self):
        """保存修复历史"""
        try:
            with open(self.fix_history_file, 'w', encoding='utf-8') as f:
                json.dump(self.fix_history, f, ensure_ascii=False, indent=2)
        except Exception as e:
            logger.error(f"保存修复历史失败: {e}")
    
    def _add_fix_record(self, fix_type: str, description: str, success: bool):
        """
        添加修复记录
        
        Args:
            fix_type: 修复类型
            description: 修复描述
            success: 是否成功
        """
        from datetime import datetime
        self.fix_history.append({
            'timestamp': datetime.now().isoformat(),
            'type': fix_type,
            'description': description,
            'success': success
        })
        
        if len(self.fix_history) > 100:
            self.fix_history = self.fix_history[-100:]
        
        self._save_fix_history()
    
    def check_and_fix_directories(self) -> Dict[str, Any]:
        """
        检查并修复必要的目录
        
        Returns:
            修复结果
        """
        required_dirs = [
            './assets',
            './assets/projects',
            './assets/audio_mixes',
            './assets/reports',
            './output',
            './output/outlines',
            './output/plans',
            './output/shots',
            './recovery',
            './config'
        ]
        
        results = {
            'total': len(required_dirs),
            'fixed': 0,
            'already_exists': 0,
            'failed': 0,
            'details': []
        }
        
        for dir_path in required_dirs:
            try:
                if not os.path.exists(dir_path):
                    os.makedirs(dir_path, exist_ok=True)
                    results['fixed'] += 1
                    results['details'].append({
                        'path': dir_path,
                        'status': 'created'
                    })
                    self._add_fix_record('directory', f"创建目录: {dir_path}", True)
                else:
                    results['already_exists'] += 1
                    results['details'].append({
                        'path': dir_path,
                        'status': 'exists'
                    })
            except Exception as e:
                results['failed'] += 1
                results['details'].append({
                    'path': dir_path,
                    'status': 'failed',
                    'error': str(e)
                })
                logger.error(f"创建目录失败: {dir_path}, 错误: {e}")
                self._add_fix_record('directory', f"创建目录失败: {dir_path}", False)
        
        return results
    
    def check_and_fix_env_file(self) -> Dict[str, Any]:
        """
        检查并修复.env文件
        
        Returns:
            修复结果
        """
        results = {
            'exists': False,
            'fixed': False,
            'errors': []
        }
        
        env_path = '.env'
        env_example_path = '.env.example'
        
        if os.path.exists(env_path):
            results['exists'] = True
            
            try:
                with open(env_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                required_vars = [
                    'DOUBAO_API_KEY',
                    'VOLCENGINE_ACCESS_KEY_ID',
                    'VOLCENGINE_ACCESS_KEY_SECRET',
                    'JIMENG_API_KEY'
                ]
                
                missing_vars = []
                for var in required_vars:
                    if f'{var}=' not in content:
                        missing_vars.append(var)
                
                if missing_vars:
                    results['errors'].append(f"缺少环境变量: {', '.join(missing_vars)}")
                
            except Exception as e:
                results['errors'].append(f"读取.env文件失败: {e}")
        
        elif os.path.exists(env_example_path):
            try:
                shutil.copy(env_example_path, env_path)
                results['fixed'] = True
                results['exists'] = True
                self._add_fix_record('env_file', '从.env.example创建.env文件', True)
            except Exception as e:
                results['errors'].append(f"复制.env.example失败: {e}")
                self._add_fix_record('env_file', '从.env.example创建.env文件失败', False)
        
        else:
            results['errors'].append('.env和.env.example都不存在')
        
        return results
    
    def check_and_fix_config(self) -> Dict[str, Any]:
        """
        检查并修复配置文件
        
        Returns:
            修复结果
        """
        results = {
            'config_module': False,
            'fixed': False,
            'errors': []
        }
        
        config_init_path = 'config/__init__.py'
        
        try:
            from config import config
            results['config_module'] = True
        except ImportError:
            if os.path.exists(config_init_path):
                results['errors'].append('config模块导入失败，但文件存在')
            else:
                try:
                    os.makedirs('config', exist_ok=True)
                    
                    default_config = '''#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AI漫剧生成系统配置
"""

import os
from pathlib import Path


class Config:
    """配置类"""
    
    BASE_DIR = Path(__file__).parent.parent
    ASSETS_DIR = BASE_DIR / 'assets'
    OUTPUT_DIR = BASE_DIR / 'output'
    
    def __init__(self):
        self.ASSETS_DIR.mkdir(parents=True, exist_ok=True)
        self.OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


config = Config()
'''
                    
                    with open(config_init_path, 'w', encoding='utf-8') as f:
                        f.write(default_config)
                    
                    results['fixed'] = True
                    self._add_fix_record('config', '创建默认config模块', True)
                except Exception as e:
                    results['errors'].append(f"创建config模块失败: {e}")
                    self._add_fix_record('config', '创建默认config模块失败', False)
        
        return results
    
    def run_all_fixes(self) -> Dict[str, Any]:
        """
        运行所有自动修复
        
        Returns:
            综合修复结果
        """
        results = {
            'directories': self.check_and_fix_directories(),
            'env_file': self.check_and_fix_env_file(),
            'config': self.check_and_fix_config()
        }
        
        overall_success = all(
            len(r.get('errors', [])) == 0 
            for r in results.values()
        )
        
        results['overall_success'] = overall_success
        
        return results
    
    def get_fix_history(self, limit: int = 20) -> List[Dict[str, Any]]:
        """
        获取修复历史
        
        Args:
            limit: 返回记录数量限制
            
        Returns:
            修复历史记录
        """
        return self.fix_history[-limit:]
