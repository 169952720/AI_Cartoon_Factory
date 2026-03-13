#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
版权检测与规避 - 完整版
增加深度学习相似度检测、版权数据库查询、智能规避策略
"""

import os
import re
import json
import hashlib
import logging
import numpy as np
from typing import Dict, List, Optional, Any, Tuple, Set
from dataclasses import dataclass, asdict
import jieba
import jieba.analyse
from difflib import SequenceMatcher
from collections import Counter
import sqlite3
from pathlib import Path
from datetime import datetime, timedelta
import requests
from bs4 import BeautifulSoup
import warnings
warnings.filterwarnings('ignore') 

logger = logging.getLogger(__name__)

# 如果可用，导入深度学习模型
try:
    import torch
    from transformers import AutoTokenizer, AutoModel
    USE_TRANSFORMERS = True
except ImportError:
    USE_TRANSFORMERS = False
    logger.warning("transformers库未安装，将使用简化版相似度检测") 

@dataclass
class CopyrightRisk:
    """版权风险数据类"""
    risk_id: str
    risk_level: str  # info, low, medium, high, critical
    risk_type: str   # character, plot, dialogue, setting, visual, name, style
    risk_description: str
    confidence: float
    similarity_score: float
    source_element: str
    potential_source: str
    original_element: str
    suggested_modification: str
    modification_examples: List[str]
    legal_basis: Optional[str] = None
    jurisdiction: Optional[str] = None
    timestamp: str = None
    
    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = datetime.now().isoformat()
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return asdict(self)
    
    def is_action_required(self) -> bool:
        """是否需要采取行动"""
        return self.risk_level in ['high', 'critical']
    
    def get_priority(self) -> int:
        """获取处理优先级"""
        priorities = {
            'critical': 1,
            'high': 2,
            'medium': 3,
            'low': 4,
            'info': 5
        }
        return priorities.get(self.risk_level, 5) 

class CopyrightChecker:
    """版权检测与规避器 - 完整版"""
    
    def __init__(self, db_path: str = "copyright_db.sqlite"):
        """
        初始化版权检测器
        
        Args:
            db_path: 版权数据库路径
        """
        logger.info("初始化版权检测器")
        
        # 初始化数据库
        self.db_path = db_path
        self._init_database()
        
        # 加载敏感元素
        self.sensitive_patterns = self._load_sensitive_patterns()
        
        # 加载版权数据库
        self.copyright_database = self._load_copyright_database()
        
        # 加载停用词
        self.stopwords = self._load_stopwords()
        
        # 初始化相似度检测模型
        self.similarity_model = self._init_similarity_model()
        
        # 配置风险阈值
        self.risk_thresholds = {
            'critical': 0.9,  # 超过90%相似度
            'high': 0.7,      # 超过70%相似度
            'medium': 0.5,    # 超过50%相似度
            'low': 0.3,       # 超过30%相似度
            'info': 0.1       # 超过10%相似度
        }
        
        # 配置检测参数
        self.detection_config = {
            'min_text_length': 10,
            'max_compare_items': 1000,
            'enable_deep_check': True,
            'enable_online_check': False,
            'cache_results': True
        }
        
        # 缓存
        self.cache = {}
        
        logger.info(f"版权检测器初始化完成，加载了{len(self.copyright_database.get('works', []))}个作品")
    
    def _init_database(self):
        """初始化数据库"""
        try:
            # 尝试连接到指定的数据库文件
            try:
                self.conn = sqlite3.connect(self.db_path)
                self.cursor = self.conn.cursor()
            except Exception as e:
                # 如果连接失败，使用内存数据库作为后备
                logger.warning(f"数据库连接失败，使用内存数据库: {e}")
                self.conn = sqlite3.connect(':memory:')
                self.cursor = self.conn.cursor()
            
            # 创建作品表
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS copyrighted_works (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    author TEXT,
                    publisher TEXT,
                    year INTEGER,
                    country TEXT,
                    work_type TEXT,
                    description TEXT,
                    elements JSON,
                    risk_level TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # 创建元素表
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS copyrighted_elements (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    work_id INTEGER,
                    element_type TEXT,
                    element_value TEXT,
                    uniqueness_score REAL,
                    protection_level TEXT,
                    FOREIGN KEY (work_id) REFERENCES copyrighted_works (id)
                )
            ''')
            
            # 创建检测记录表
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS detection_records (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    content_hash TEXT,
                    content_type TEXT,
                    risk_summary JSON,
                    total_risks INTEGER,
                    highest_risk TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            self.conn.commit()
            logger.info("数据库初始化完成")
            
        except Exception as e:
            logger.error(f"数据库初始化失败: {e}")
    
    def _load_sensitive_patterns(self) -> Dict[str, Any]:
        """加载敏感模式"""
        patterns = {
            'character_names': self._load_character_names(),
            'character_traits': self._load_character_traits(),
            'plot_archetypes': self._load_plot_archetypes(),
            'world_settings': self._load_world_settings(),
            'magic_systems': self._load_magic_systems(),
            'famous_dialogues': self._load_famous_dialogues(),
            'visual_styles': self._load_visual_styles(),
            'trope_patterns': self._load_trope_patterns()
        }
        
        # 计算每个模式的权重
        pattern_weights = {
            'character_names': 0.9,
            'character_traits': 0.7,
            'plot_archetypes': 0.5,
            'world_settings': 0.8,
            'magic_systems': 0.9,
            'famous_dialogues': 0.8,
            'visual_styles': 0.6,
            'trope_patterns': 0.4
        }
        
        return {
            'patterns': patterns,
            'weights': pattern_weights
        }
    
    def _load_character_names(self) -> Dict[str, Dict]:
        """加载角色名数据库"""
        # 这里应该从数据库加载，暂时使用内置数据
        famous_characters = {
            # 日漫
            "naruto": {"name": "漩涡鸣人", "work": "火影忍者", "risk": "high"},
            "sasuke": {"name": "宇智波佐助", "work": "火影忍者", "risk": "high"},
            "luffy": {"name": "蒙奇·D·路飞", "work": "海贼王", "risk": "high"},
            "zoro": {"name": "罗罗诺亚·索隆", "work": "海贼王", "risk": "high"},
            "goku": {"name": "孙悟空", "work": "龙珠", "risk": "high"},
            "saitama": {"name": "埼玉", "work": "一拳超人", "risk": "medium"},
            
            # 国漫/网文
            "tang_san": {"name": "唐三", "work": "斗罗大陆", "risk": "high"},
            "xiao_yan": {"name": "萧炎", "work": "斗破苍穹", "risk": "high"},
            "ye_fan": {"name": "叶凡", "work": "遮天", "risk": "medium"},
            "han_li": {"name": "韩立", "work": "凡人修仙传", "risk": "medium"},
            
            # 西方
            "harry": {"name": "哈利·波特", "work": "哈利波特", "risk": "high"},
            "frodo": {"name": "佛罗多·巴金斯", "work": "魔戒", "risk": "high"},
            "luke": {"name": "卢克·天行者", "work": "星球大战", "risk": "high"},
        }
        
        return famous_characters
    
    def _load_character_traits(self) -> Dict[str, List]:
        """加载角色特征"""
        return {
            "sharingan": ["写轮眼", "血轮眼", "写轮眼", "宇智波"],
            "byakugan": ["白眼", "日向"],
            "nine_tails": ["九尾", "九喇嘛", "尾兽"],
            "devil_fruit": ["恶魔果实", "自然系", "动物系", "超人系"],
            "haki": ["霸气", "见闻色", "武装色", "霸王色"],
            "chakra": ["查克拉", "查克拉", "忍术"],
            "qi": ["真气", "内力", "斗气", "灵气"],
            "soul_ring": ["魂环", "武魂", "魂技"],
        }
    
    def _load_plot_archetypes(self) -> Dict[str, Dict]:
        """加载情节原型"""
        return {
            "hero_journey": {
                "pattern": ["平凡开始", "召唤冒险", "拒绝召唤", "遇见导师",
                           "第一次考验", "接近最深处", "严峻考验", "获得奖赏",
                           "返回之路", "复活", "携带万能药回归"],
                "risk": "low"
            },
            "revenge": {
                "pattern": ["家族被灭", "隐忍修炼", "发现真相", "开始复仇",
                           "逐个击破", "最终对决", "真相大白"],
                "risk": "low"
            },
            "isekai": {
                "pattern": ["意外死亡", "转生异界", "获得金手指", "开始冒险",
                           "结识伙伴", "对抗敌人", "成为强者"],
                "risk": "low"
            },
            "cultivation": {
                "pattern": ["资质低劣", "获得奇遇", "刻苦修炼", "突破境界",
                           "打脸敌人", "探索秘境", "飞升上界"],
                "risk": "low"
            }
        }
    
    def _load_world_settings(self) -> Dict[str, Dict]:
        """加载世界观设定"""
        return {
            "naruto_world": {
                "elements": ["忍者", "忍村", "火影", "影", "忍术", "幻术", "体术"],
                "risk": "high"
            },
            "one_piece_world": {
                "elements": ["海贼", "海军", "世界政府", "伟大航路", "新世界"],
                "risk": "high"
            },
            "xianxia_world": {
                "elements": ["修仙", "修真", "宗门", "长老", "弟子", "秘境", "法宝"],
                "risk": "low"
            },
            "magic_world": {
                "elements": ["魔法", "巫师", "魔杖", "咒语", "魔法学校", "魔法部"],
                "risk": "medium"
            }
        }
    
    def _load_magic_systems(self) -> Dict[str, Dict]:
        """加载魔法系统"""
        return {
            "naruto_system": {
                "elements": ["查克拉", "忍术", "血继限界", "通灵术", "封印术"],
                "risk": "high"
            },
            "one_piece_system": {
                "elements": ["恶魔果实", "霸气", "六式", "生命归还"],
                "risk": "high"
            },
            "cultivation_system": {
                "elements": ["炼气", "筑基", "金丹", "元婴", "化神", "渡劫", "飞升"],
                "risk": "low"
            },
            "harry_potter_system": {
                "elements": ["魔杖", "咒语", "魔药", "变形术", "守护神咒"],
                "risk": "high"
            }
        }
    
    def _load_famous_dialogues(self) -> Dict[str, str]:
        """加载著名台词"""
        return {
            "luffy_quote": "我是要成为海贼王的男人！",
            "naruto_quote": "我要成为火影！",
            "goku_quote": "龟派气功！",
            "saitama_quote": "我变秃了，也变强了。",
            "xiao_yan_quote": "三十年河东，三十年河西，莫欺少年穷！",
            "ye_fan_quote": "我为天帝，当镇压世间一切敌！",
            "harry_quote": "Expecto Patronum!",
            "darth_vader_quote": "我是你父亲。"
        }
    
    def _load_visual_styles(self) -> Dict[str, List]:
        """加载视觉风格"""
        return {
            "ghibli_style": ["吉卜力", "宫崎骏", "天空之城", "龙猫"],
            "shinkai_style": ["新海诚", "你的名字", "天气之子", "秒速五厘米"],
            "one_piece_style": ["尾田", "海贼王画风", "夸张表情"],
            "naruto_style": ["岸本", "火影画风", "忍术特效"],
            "attack_on_titan_style": ["进击的巨人", "调查兵团", "立体机动装置"]
        }
    
    def _load_trope_patterns(self) -> Dict[str, Dict]:
        """加载套路模式"""
        return {
            "underdog": {
                "pattern": ["废柴", "废物", "被退婚", "被退学", "被逐出"],
                "risk": "low"
            },
            "cheat": {
                "pattern": ["金手指", "外挂", "系统", "老爷爷", "传承"],
                "risk": "low"
            },
            "face_slapping": {
                "pattern": ["打脸", "装逼", "扮猪吃虎", "震惊", "不敢相信"],
                "risk": "low"
            },
            "harem": {
                "pattern": ["后宫", "多个女主", "红颜知己", "暧昧"],
                "risk": "low"
            }
        }
    
    def _load_copyright_database(self) -> Dict[str, Any]:
        """加载版权数据库"""
        try:
            # 尝试从数据库加载
            self.cursor.execute("SELECT COUNT(*) FROM copyrighted_works")
            count = self.cursor.fetchone()[0]
            
            if count == 0:
                # 加载内置数据
                return self._load_default_copyright_data()
            else:
                return self._load_from_database()
                
        except Exception as e:
            logger.error(f"加载版权数据库失败: {e}")
            return self._load_default_copyright_data()
    
    def _load_stopwords(self) -> Set[str]:
        """加载停用词"""
        return {
            '的', '了', '在', '是', '我', '有', '和', '就',
            '不', '人', '都', '一', '一个', '上', '也', '很',
            '到', '说', '要', '去', '你', '会', '着', '没有',
            '看', '好', '自己', '这', '那', '他', '她', '它'
        }
    
    def _init_similarity_model(self):
        """初始化相似度模型"""
        if USE_TRANSFORMERS:
            try:
                # 使用轻量级模型
                model_name = "bert-base-chinese"
                tokenizer = AutoTokenizer.from_pretrained(model_name)
                model = AutoModel.from_pretrained(model_name)
                
                logger.info(f"加载相似度模型: {model_name}")
                return {"tokenizer": tokenizer, "model": model}
            except Exception as e:
                logger.error(f"加载深度学习模型失败: {e}")
        
        # 使用传统方法
        logger.info("使用传统相似度计算方法")
        return None
    
    def _load_default_copyright_data(self) -> Dict[str, Any]:
        """加载默认版权数据"""
        return {
            "works": [
                {
                    "id": 1,
                    "title": "火影忍者",
                    "author": "岸本齐史",
                    "elements": {
                        "characters": ["漩涡鸣人", "宇智波佐助", "春野樱", "卡卡西"],
                        "world": ["忍者", "忍村", "火影", "尾兽"],
                        "magic": ["查克拉", "忍术", "血继限界", "瞳术"],
                        "organizations": ["晓", "木叶", "砂隐", "雾隐"]
                    }
                },
                {
                    "id": 2,
                    "title": "海贼王",
                    "author": "尾田荣一郎",
                    "elements": {
                        "characters": ["蒙奇·D·路飞", "罗罗诺亚·索隆", "娜美"],
                        "world": ["海贼", "海军", "伟大航路", "恶魔果实"],
                        "magic": ["霸气", "恶魔果实", "六式"],
                        "organizations": ["草帽海贼团", "海军总部", "四皇"]
                    }
                }
            ],
            "last_updated": datetime.now().isoformat()
        }
    
    def _load_from_database(self) -> Dict[str, Any]:
        """从数据库加载数据"""
        works = []
        
        self.cursor.execute("""
            SELECT id, title, author, publisher, year, work_type, elements
            FROM copyrighted_works
            WHERE risk_level IN ('high', 'critical')
        """)
        
        for row in self.cursor.fetchall():
            work = {
                "id": row[0],
                "title": row[1],
                "author": row[2],
                "publisher": row[3],
                "year": row[4],
                "type": row[5],
                "elements": json.loads(row[6]) if row[6] else {}
            }
            works.append(work)
        
        return {
            "works": works,
            "last_updated": datetime.now().isoformat()
        }
    
    def check_copyright_risk(
        self,
        content: Dict[str, Any],
        content_type: str = "novel",
        check_level: str = "standard"
    ) -> Dict[str, Any]:
        """
        检查版权风险 - 完整版
        
        Args:
            content: 内容数据
            content_type: 内容类型 (novel, script, character, scene, dialogue, visual)
            check_level: 检查级别 (quick, standard, thorough)
            
        Returns:
            风险分析结果
        """
        logger.info(f"开始{check_level}级别的{content_type}版权检查")
        
        try:
            # 生成内容哈希
            content_hash = self._generate_content_hash(content)
            
            # 检查缓存
            if self.detection_config['cache_results'] and content_hash in self.cache:
                logger.info("从缓存获取结果")
                return self.cache[content_hash]
            
            # 执行检查
            start_time = datetime.now()
            all_risks = []
            
            # 根据内容类型调用不同的检查方法
            check_methods = {
                "novel": self._check_novel_content,
                "script": self._check_script_content,
                "character": self._check_character_content,
                "scene": self._check_scene_content,
                "dialogue": self._check_dialogue_content,
                "visual": self._check_visual_content
            }
            
            if content_type in check_methods:
                all_risks = check_methods[content_type](content, check_level)
            else:
                logger.warning(f"未知的内容类型: {content_type}")
                all_risks = self._check_general_content(content, check_level)
            
            # 执行深度检查
            if self.detection_config['enable_deep_check'] and check_level in ['standard', 'thorough']:
                deep_risks = self._perform_deep_check(content, content_type)
                all_risks.extend(deep_risks)
            
            # 在线检查
            if self.detection_config['enable_online_check'] and check_level == 'thorough':
                online_risks = self._perform_online_check(content, content_type)
                all_risks.extend(online_risks)
            
            # 汇总结果
            risk_summary = self._summarize_risks(all_risks)
            execution_time = (datetime.now() - start_time).total_seconds()
            
            result = {
                "content_hash": content_hash,
                "content_type": content_type,
                "check_level": check_level,
                "execution_time": execution_time,
                "total_risks": len(all_risks),
                "risk_summary": risk_summary,
                "detailed_risks": [risk.to_dict() for risk in all_risks],
                "suggested_actions": self._generate_suggested_actions(all_risks),
                "compliance_score": self._calculate_compliance_score(all_risks),
                "timestamp": datetime.now().isoformat()
            }
            
            # 保存到数据库
            self._save_detection_record(content_hash, content_type, result)
            
            # 缓存结果
            if self.detection_config['cache_results']:
                self.cache[content_hash] = result
            
            logger.info(f"版权检查完成，发现{len(all_risks)}个风险，最高风险等级: {risk_summary['highest_risk']}")
            return result
            
        except Exception as e:
            logger.error(f"版权风险检查失败: {e}")
            return {
                'content_hash': '',
                'content_type': content_type,
                'check_level': check_level,
                'execution_time': 0,
                'total_risks': 0,
                'risk_summary': {'highest_risk': 'info', 'total_score': 0.0},
                'detailed_risks': [],
                'suggested_actions': ['检查过程中出现错误，请稍后重试'],
                'compliance_score': 0.0,
                'timestamp': datetime.now().isoformat()
            }
    
    def _generate_content_hash(self, content: Dict[str, Any]) -> str:
        """生成内容哈希"""
        content_str = json.dumps(content, sort_keys=True, ensure_ascii=False)
        return hashlib.md5(content_str.encode()).hexdigest()
    
    def _check_novel_content(self, novel: Dict[str, Any], check_level: str) -> List[CopyrightRisk]:
        """检查小说内容"""
        risks = []
        
        # 检查标题
        title = novel.get("title", "")
        if title:
            title_risks = self._analyze_title(title, "novel_title")
            risks.extend(title_risks)
        
        # 检查简介
        summary = novel.get("summary", "") or novel.get("content", "")
        if summary:
            summary_risks = self._analyze_text(summary, "novel_summary", check_level)
            risks.extend(summary_risks)
        
        # 检查角色
        characters = novel.get("characters", [])
        for char in characters:
            char_risks = self._analyze_character(char, check_level)
            risks.extend(char_risks)
        
        # 检查情节
        plot = novel.get("plot", "")
        if plot:
            plot_risks = self._analyze_plot(plot, check_level)
            risks.extend(plot_risks)
        
        # 检查世界观
        world = novel.get("world_setting", "")
        if world:
            world_risks = self._analyze_world_setting(world, check_level)
            risks.extend(world_risks)
        
        # 检查魔法系统
        magic = novel.get("magic_system", "")
        if magic:
            magic_risks = self._analyze_magic_system(magic, check_level)
            risks.extend(magic_risks)
        
        return risks
    
    def _check_script_content(self, script: Dict[str, Any], check_level: str) -> List[CopyrightRisk]:
        """检查剧本内容"""
        risks = []
        
        # 检查场景
        scenes = script.get("scenes", [])
        for scene in scenes:
            scene_risks = self._analyze_scene(scene, check_level)
            risks.extend(scene_risks)
        
        # 检查对话
        dialogues = script.get("dialogues", [])
        for dialogue in dialogues:
            dialogue_risks = self._analyze_dialogue(dialogue, check_level)
            risks.extend(dialogue_risks)
        
        return risks
    
    def _check_character_content(self, character: Dict[str, Any], check_level: str) -> List[CopyrightRisk]:
        """检查角色内容"""
        return self._analyze_character(character, check_level)
    
    def _check_scene_content(self, scene: Dict[str, Any], check_level: str) -> List[CopyrightRisk]:
        """检查场景内容"""
        return self._analyze_scene(scene, check_level)
    
    def _check_dialogue_content(self, dialogue: Dict[str, Any], check_level: str) -> List[CopyrightRisk]:
        """检查对话内容"""
        return self._analyze_dialogue(dialogue, check_level)
    
    def _check_visual_content(self, visual: Dict[str, Any], check_level: str) -> List[CopyrightRisk]:
        """检查视觉内容"""
        risks = []
        description = visual.get("description", "") or visual.get("prompt", "")
        if description:
            text_risks = self._analyze_text(description, "visual_content", check_level)
            risks.extend(text_risks)
        
        # 检查风格描述
        style = visual.get("style", "")
        if style:
            style_risks = self._analyze_visual_style(style, check_level)
            risks.extend(style_risks)
        
        # 检查元素
        elements = visual.get("elements", [])
        for element in elements:
            element_risks = self._analyze_visual_element(element, check_level)
            risks.extend(element_risks)
        
        return risks
    
    def _check_general_content(self, content: Dict[str, Any], check_level: str) -> List[CopyrightRisk]:
        """检查通用内容"""
        risks = []
        
        # 转换为文本进行分析
        content_text = json.dumps(content, ensure_ascii=False)
        
        if len(content_text) > self.detection_config['min_text_length']:
            text_risks = self._analyze_text(content_text, "general_content", check_level)
            risks.extend(text_risks)
        
        return risks
    
    def _analyze_title(self, title: str, element_type: str) -> List[CopyrightRisk]:
        """分析标题"""
        risks = []
        
        # 检查与著名作品标题的相似度
        for work in self.copyright_database.get("works", []):
            work_title = work.get("title", "")
            if work_title:
                similarity = self._calculate_text_similarity(title, work_title)
                
                if similarity >= self.risk_thresholds['medium']:
                    risk_id = f"title_similarity_{hashlib.md5(title.encode()).hexdigest()[:8]}"
                    
                    risk = CopyrightRisk(
                        risk_id=risk_id,
                        risk_level="high" if similarity > 0.8 else "medium",
                        risk_type="title",
                        risk_description=f"标题与作品'{work_title}'相似度过高",
                        confidence=similarity,
                        similarity_score=similarity,
                        source_element=work_title,
                        potential_source=work.get("title", "未知作品"),
                        original_element=title,
                        suggested_modification="修改标题，使其更具独特性",
                        modification_examples=self._generate_title_variations(title),
                        legal_basis="标题相似度超过70%可能构成侵权"
                    )
                    risks.append(risk)
        
        return risks
    
    def _analyze_text(self, text: str, element_type: str, check_level: str) -> List[CopyrightRisk]:
        """分析文本内容"""
        risks = []
        
        if len(text) < self.detection_config['min_text_length']:
            return risks
        
        # 分词提取关键词
        keywords = jieba.analyse.extract_tags(text, topK=20, withWeight=True)
        
        # 检查关键词
        for keyword, weight in keywords:
            if keyword in self.stopwords or len(keyword) < 2:
                continue
            
            keyword_risks = self._check_keyword_risk(keyword, element_type, weight)
            risks.extend(keyword_risks)
        
        # 检查文本相似度
        if check_level in ['standard', 'thorough']:
            similarity_risks = self._check_text_similarity(text, element_type)
            risks.extend(similarity_risks)
        
        return risks
    
    def _analyze_character(self, character: Dict[str, Any], check_level: str) -> List[CopyrightRisk]:
        """分析角色"""
        risks = []
        
        # 检查姓名
        name = character.get("name", "")
        if name:
            name_risks = self._analyze_character_name(name, character)
            risks.extend(name_risks)
        
        # 检查外貌
        appearance = character.get("appearance", "")
        if appearance:
            appearance_risks = self._analyze_character_appearance(appearance, character)
            risks.extend(appearance_risks)
        
        # 检查背景
        background = character.get("background", "")
        if background:
            background_risks = self._analyze_character_background(background, character)
            risks.extend(background_risks)
        
        # 检查能力
        abilities = character.get("abilities", "")
        if abilities:
            ability_risks = self._analyze_character_abilities(abilities, character)
            risks.extend(ability_risks)
        
        return risks
    
    def _analyze_character_name(self, name: str, character: Dict[str, Any]) -> List[CopyrightRisk]:
        """分析角色姓名"""
        risks = []
        
        # 检查完全匹配
        exact_match_found = False
        for char_id, char_info in self.sensitive_patterns['patterns']['character_names'].items():
            if name == char_info['name']:
                risk_id = f"character_name_exact_{hashlib.md5(name.encode()).hexdigest()[:8]}"
                
                risk = CopyrightRisk(
                    risk_id=risk_id,
                    risk_level=char_info.get('risk', 'high'),
                    risk_type="character_name",
                    risk_description=f"角色名与'{char_info['work']}'中的'{name}'完全相同",
                    confidence=0.95,
                    similarity_score=1.0,
                    source_element=name,
                    potential_source=char_info['work'],
                    original_element=name,
                    suggested_modification="修改角色名，保持角色定位但使用不同名称",
                    modification_examples=self._generate_name_variations(name),
                    legal_basis="使用著名作品的独创角色名可能构成侵权"
                )
                risks.append(risk)
                exact_match_found = True
                break
        
        # 检查相似匹配
        if not exact_match_found:
            for char_id, char_info in self.sensitive_patterns['patterns']['character_names'].items():
                similarity = self._calculate_name_similarity(name, char_info['name'])
                
                if similarity >= self.risk_thresholds['medium']:
                    risk_id = f"character_name_similar_{hashlib.md5(name.encode()).hexdigest()[:8]}"
                    
                    risk = CopyrightRisk(
                        risk_id=risk_id,
                        risk_level="medium" if similarity < 0.8 else "high",
                        risk_type="character_name",
                        risk_description=f"角色名与'{char_info['work']}'中的'{char_info['name']}'相似度过高",
                        confidence=similarity,
                        similarity_score=similarity,
                        source_element=char_info['name'],
                        potential_source=char_info['work'],
                        original_element=name,
                        suggested_modification="修改角色名，增加差异化",
                        modification_examples=self._generate_name_variations(name),
                        legal_basis="名称相似度超过50%可能产生混淆"
                    )
                    risks.append(risk)
        
        return risks
    
    def _analyze_visual_style(self, style: str, check_level: str) -> List[CopyrightRisk]:
        """分析视觉风格"""
        risks = []
        
        # 检查著名风格
        for style_name, style_elements in self.sensitive_patterns['patterns']['visual_styles'].items():
            for element in style_elements:
                if element in style:
                    risk_id = f"visual_style_{hashlib.md5(element.encode()).hexdigest()[:8]}"
                    
                    risk = CopyrightRisk(
                        risk_id=risk_id,
                        risk_level="medium",
                        risk_type="visual_style",
                        risk_description=f"视觉风格包含著名风格元素: {element}",
                        confidence=0.6,
                        similarity_score=0.5,
                        source_element=element,
                        potential_source=style_name,
                        original_element=style,
                        suggested_modification="混合多种风格，创造独特视觉语言",
                        modification_examples=self._generate_style_variations(style, element),
                        legal_basis="独特的艺术风格可能受版权保护"
                    )
                    risks.append(risk)
        
        return risks
    
    def _analyze_visual_element(self, element: str, check_level: str) -> List[CopyrightRisk]:
        """分析视觉元素"""
        # 暂时使用文本分析
        return self._analyze_text(element, "visual_element", "quick")
    
    def _calculate_text_similarity(self, text1: str, text2: str) -> float:
        """计算文本相似度"""
        if not text1 or not text2:
            return 0.0
        
        # 使用SequenceMatcher计算相似度
        similarity = SequenceMatcher(None, text1, text2).ratio()
        
        return similarity
    
    def _generate_title_variations(self, title: str) -> List[str]:
        """生成标题变体"""
        variations = []
        
        # 添加前缀
        prefixes = ["新", "异", "奇", "秘", "传", "记", "录", "志"]
        for prefix in prefixes:
            variations.append(f"{prefix}{title}")
        
        # 添加后缀
        suffixes = ["传奇", "物语", "奇谭", "秘闻", "异闻录"]
        for suffix in suffixes:
            variations.append(f"{title}{suffix}")
        
        # 修改词语
        words = title.split()
        if len(words) > 1:
            variations.append(f"{words[1]}之{words[0]}")
        
        return variations[:5]  # 返回前5个
    
    def _generate_name_variations(self, name: str) -> List[str]:
        """生成名字变体"""
        variations = []
        
        # 同音字替换
        homophones = {
            "宇": ["羽", "雨", "禹", "予"],
            "智": ["知", "治", "志", "致"],
            "波": ["博", "伯", "勃", "泊"],
            "鸣": ["明", "名", "铭", "冥"],
            "佐": ["作", "坐", "昨", "祚"],
            "助": ["柱", "住", "注", "祝"]
        }
        
        for char, replacements in homophones.items():
            if char in name:
                for rep in replacements:
                    new_name = name.replace(char, rep)
                    variations.append(new_name)
        
        # 添加修饰
        modifiers = ["小", "大", "老", "阿"]
        for mod in modifiers:
            variations.append(f"{mod}{name}")
        
        return list(set(variations))[:5]
    
    def _calculate_name_similarity(self, name1: str, name2: str) -> float:
        """计算姓名相似度"""
        # 移除常见后缀
        suffixes = ["君", "さん", "様", "先生", "老师", "大师", "尊者"]
        clean_name1 = name1
        clean_name2 = name2
        
        for suffix in suffixes:
            if clean_name1.endswith(suffix):
                clean_name1 = clean_name1[:-len(suffix)]
            if clean_name2.endswith(suffix):
                clean_name2 = clean_name2[:-len(suffix)]
        
        # 计算相似度
        if clean_name1 == clean_name2:
            return 0.9
        
        similarity = SequenceMatcher(None, clean_name1, clean_name2).ratio()
        
        # 检查是否包含相同字符
        common_chars = set(clean_name1) & set(clean_name2)
        if len(common_chars) >= 2:
            similarity = max(similarity, 0.6)
        
        return similarity
    
    def _generate_appearance_variations(self, appearance: str, element: str) -> List[str]:
        """生成外貌变体"""
        replacements = {
            "写轮眼": ["星辰眼", "幻瞳", "灵眸", "天眼"],
            "白眼": ["银瞳", "冰瞳", "明眸", "清目"],
            "九尾": ["九灵", "九窍", "九元", "九曜"],
            "恶魔果实": ["天赐果", "灵源果", "异能果", "天赋果"]
        }
        
        if element in replacements:
            return [appearance.replace(element, rep) for rep in replacements[element][:2]]
        
        return [appearance]
    
    def _generate_background_variations(self, background: str, element: str) -> List[str]:
        """生成背景变体"""
        variations = []
        
        if "孤儿" in element:
            variations.append(background.replace("孤儿", "家族唯一的希望"))
            variations.append(background.replace("孤儿", "被神秘组织收养的孩子"))
        
        if "转世" in element:
            variations.append(background.replace("转世", "觉醒前世记忆"))
            variations.append(background.replace("转世", "获得神秘传承"))
        
        return variations
    
    def _generate_ability_variations(self, abilities: str, element: str) -> List[str]:
        """生成能力变体"""
        replacements = {
            "查克拉": ["灵气", "元气", "源力", "魂力"],
            "忍术": ["术法", "法诀", "秘术", "神通"],
            "霸气": ["威压", "气势", "领域", "灵压"],
            "魂环": ["灵环", "法环", "光环", "元环"]
        }
        
        if element in replacements:
            return [abilities.replace(element, rep) for rep in replacements[element][:2]]
        
        return [abilities]
    
    def _generate_plot_variations(self, plot: str, matched_patterns: List[str]) -> List[str]:
        """生成情节变体"""
        variations = []
        
        # 添加反转
        variations.append(f"{plot} 然而这一切背后另有真相。")
        variations.append(f"{plot} 但主角发现自己的记忆被修改过。")
        
        return variations
    
    def _generate_world_variations(self, world: str, matched_elements: List[str]) -> List[str]:
        """生成世界观变体"""
        variations = []
        
        # 混合不同设定
        mixed_world = world
        for element in matched_elements[:2]:
            if "忍者" in element:
                mixed_world = mixed_world.replace("忍者", "侠客")
            if "海贼" in element:
                mixed_world = mixed_world.replace("海贼", "探险家")
        
        variations.append(mixed_world)
        
        return variations
    
    def _generate_magic_variations(self, magic: str, matched_elements: List[str]) -> List[str]:
        """生成魔法系统变体"""
        variations = []
        
        # 重新命名系统
        renamed_magic = magic
        for element in matched_elements[:2]:
            if "查克拉" in element:
                renamed_magic = renamed_magic.replace("查克拉", "灵气")
            if "恶魔果实" in element:
                renamed_magic = renamed_magic.replace("恶魔果实", "天赋印记")
        
        variations.append(renamed_magic)
        
        return variations
    
    def _generate_dialogue_variations(self, dialogue: str) -> List[str]:
        """生成对话变体"""
        variations = []
        
        # 同义改写
        synonyms = {
            "我要成为海贼王": ["我的目标是海贼王", "海贼王是我的梦想", "我必成为海贼王"],
            "我要成为火影": ["火影之位我必得", "我的梦想是成为火影", "火影是我的目标"],
            "莫欺少年穷": ["少年终有出头日", "莫笑少年穷困时", "少年志气不可欺"]
        }
        
        for original, replacements in synonyms.items():
            if original in dialogue:
                for rep in replacements:
                    variations.append(dialogue.replace(original, rep))
                break
        
        if not variations:
            # 简单改写
            variations.append(dialogue + " 这就是我的决心。")
            variations.append("我发誓，" + dialogue)
        
        return variations[:3]
    
    def _generate_style_variations(self, style: str, element: str) -> List[str]:
        """生成风格变体"""
        variations = []
        
        # 混合风格
        mixed_styles = [
            f"混合{style}与水墨画风格",
            f"在{style}基础上加入赛博朋克元素",
            f"{style}与民俗风格的结合"
        ]
        
        variations.extend(mixed_styles)
        
        return variations
    
    def _content_to_text(self, content: Dict[str, Any], content_type: str) -> str:
        """将内容转换为文本"""
        texts = []
        
        if content_type == "novel":
            texts.append(content.get("title", ""))
            texts.append(content.get("summary", ""))
            texts.append(content.get("plot", ""))
            texts.append(content.get("world_setting", ""))
            
            for char in content.get("characters", []):
                if isinstance(char, dict):
                    texts.append(char.get("name", ""))
                    texts.append(char.get("description", ""))
        
        elif content_type == "script":
            for scene in content.get("scenes", []):
                if isinstance(scene, dict):
                    texts.append(scene.get("description", ""))
            
            for dialogue in content.get("dialogues", []):
                if isinstance(dialogue, dict):
                    texts.append(dialogue.get("text", ""))
        
        return " ".join([t for t in texts if t])
    
    def _check_semantic_similarity(self, text: str, element_type: str) -> List[CopyrightRisk]:
        """检查语义相似度（使用深度学习）"""
        risks = []
        
        if not self.similarity_model or not USE_TRANSFORMERS:
            return risks
        
        try:
            # 获取文本嵌入
            text_embedding = self._get_text_embedding(text)
            
            if text_embedding is None:
                return risks
            
            # 示例：检查与一些常见描述的相似度
            reference_texts = [
                "一个少年梦想成为最强的忍者",
                "在异世界转生获得强大能力",
                "修仙者逆天改命的故事"
            ]
            
            for ref_text in reference_texts:
                ref_embedding = self._get_text_embedding(ref_text)
                
                if ref_embedding is not None:
                    similarity = self._cosine_similarity(text_embedding, ref_embedding)
                    
                    if similarity > 0.8:  # 语义相似度阈值
                        risk_id = f"semantic_similarity_{hashlib.md5(text[:20].encode()).hexdigest()[:8]}"
                        
                        risk = CopyrightRisk(
                            risk_id=risk_id,
                            risk_level="medium",
                            risk_type=element_type,
                            risk_description=f"内容语义与常见描述高度相似",
                            confidence=similarity,
                            similarity_score=similarity,
                            source_element=ref_text,
                            potential_source="常见情节描述",
                            original_element=text[:100],
                            suggested_modification="增加独特的情节转折或设定细节",
                            modification_examples=[],
                            legal_basis="思想不受保护，但表达方式受保护"
                        )
                        risks.append(risk)
        except Exception as e:
            logger.error(f"语义相似度计算失败: {e}")
        
        return risks
    
    def _check_structure_similarity(self, content: Dict[str, Any], content_type: str) -> List[CopyrightRisk]:
        """检查结构相似度"""
        risks = []
        
        # 提取结构特征
        if content_type == "novel":
            structure_features = self._extract_novel_structure(content)
            
            # 检查与常见结构的相似度
            common_structures = {
                "hero_journey": ["平凡开始", "召唤", "导师", "考验", "最终战斗", "回归"],
                "three_act": ["建置", "对抗", "结局"],
                "monomyth": ["出发", "启蒙", "回归"]
            }
            
            for struct_name, struct_elements in common_structures.items():
                similarity = self._calculate_structure_similarity(structure_features, struct_elements)
                
                if similarity > 0.7:
                    risk_id = f"structure_similarity_{struct_name}"
                    
                    risk = CopyrightRisk(
                        risk_id=risk_id,
                        risk_level="low",
                        risk_type="structure",
                        risk_description=f"故事结构与'{struct_name}'高度相似",
                        confidence=similarity,
                        similarity_score=similarity,
                        source_element=struct_name,
                        potential_source="经典故事结构",
                        original_element=str(structure_features),
                        suggested_modification="在经典结构基础上增加独特转折",
                        modification_examples=[],
                        legal_basis="故事结构通常不受版权保护"
                    )
                    risks.append(risk)
        
        return risks
    
    def _check_online_similarity(self, text: str, element_type: str) -> List[CopyrightRisk]:
        """在线检查相似度"""
        risks = []
        
        # 这里实现简单的网络搜索检查
        # 注意：实际使用需要遵守网站的使用条款
        
        try:
            # 构建搜索查询
            search_query = f'"{text[:50]}"'
            
            # 这里只是示例，实际应该使用搜索引擎API
            # response = requests.get(f" `https://www.baidu.com/s?wd={search_query}` ")
            
            # 解析结果...
            
            # 暂时返回空列表
            return risks
            
        except Exception as e:
            logger.error(f"在线检查失败: {e}")
            return risks
    
    def _generate_keyword_variations(self, keyword: str) -> List[str]:
        """生成关键词变体"""
        variations = []
        
        # 同义词
        synonyms = {
            "查克拉": ["灵气", "内力", "真气"],
            "忍术": ["法术", "秘术", "神通"],
            "霸气": ["威压", "气势", "领域"],
            "魂环": ["灵环", "法环", "光环"]
        }
        
        if keyword in synonyms:
            variations.extend(synonyms[keyword])
        
        return variations
    
    def _generate_text_variations(self, text: str) -> List[str]:
        """生成文本变体"""
        variations = []
        
        # 简单改写
        if len(text) > 50:
            variations.append(f"重新构思：{text[:50]}...")
            variations.append(f"另一种表述：{text[:50]}...")
        
        return variations
    
    def _get_text_embedding(self, text: str) -> Optional[np.ndarray]:
        """获取文本嵌入向量"""
        if not self.similarity_model or not USE_TRANSFORMERS:
            return None
        
        try:
            tokenizer = self.similarity_model["tokenizer"]
            model = self.similarity_model["model"]
            
            inputs = tokenizer(text, return_tensors="pt", truncation=True, max_length=512)
            
            with torch.no_grad():
                outputs = model(**inputs)
            
            # 使用[CLS] token的表示
            embedding = outputs.last_hidden_state[:, 0, :].numpy()
            
            return embedding.flatten()
            
        except Exception as e:
            logger.error(f"获取文本嵌入失败: {e}")
            return None
    
    def _cosine_similarity(self, vec1: np.ndarray, vec2: np.ndarray) -> float:
        """计算余弦相似度"""
        dot_product = np.dot(vec1, vec2)
        norm1 = np.linalg.norm(vec1)
        norm2 = np.linalg.norm(vec2)
        
        if norm1 == 0 or norm2 == 0:
            return 0.0
        
        return dot_product / (norm1 * norm2)
    
    def _extract_novel_structure(self, novel: Dict[str, Any]) -> List[str]:
        """提取小说结构特征"""
        features = []
        
        plot = novel.get("plot", "")
        if plot:
            # 提取关键词
            keywords = jieba.analyse.extract_tags(plot, topK=10)
            features.extend(keywords)
        
        return features
    
    def _calculate_structure_similarity(self, features1: List[str], features2: List[str]) -> float:
        """计算结构相似度"""
        if not features1 or not features2:
            return 0.0
        
        # 计算Jaccard相似度
        set1 = set(features1)
        set2 = set(features2)
        
        intersection = len(set1 & set2)
        union = len(set1 | set2)
        
        if union == 0:
            return 0.0
        
        return intersection / union
    
    def _check_keyword_risk(self, keyword: str, element_type: str, weight: float) -> List[CopyrightRisk]:
        """检查关键词风险"""
        risks = []
        
        # 检查是否在敏感元素中
        for category, patterns in self.sensitive_patterns['patterns'].items():
            if isinstance(patterns, dict):
                for key, value in patterns.items():
                    if isinstance(value, dict) and 'elements' in value:
                        if keyword in value['elements']:
                            risk_level = value.get('risk', 'medium')
                            
                            risk_id = f"keyword_{hashlib.md5(keyword.encode()).hexdigest()[:8]}"
                            
                            risk = CopyrightRisk(
                                risk_id=risk_id,
                                risk_level=risk_level,
                                risk_type=element_type,
                                risk_description=f"包含敏感关键词: {keyword}",
                                confidence=weight,
                                similarity_score=0.6,
                                source_element=keyword,
                                potential_source=key,
                                original_element=keyword,
                                suggested_modification="替换敏感关键词，使用同义或原创词汇",
                                modification_examples=self._generate_keyword_variations(keyword),
                                legal_basis="独创术语可能受保护"
                            )
                            risks.append(risk)
        
        return risks
    
    def _check_text_similarity(self, text: str, element_type: str) -> List[CopyrightRisk]:
        """检查文本相似度"""
        risks = []
        
        # 与数据库中的作品进行比较
        for work in self.copyright_database.get("works", []):
            work_elements = work.get("elements", {})
            
            # 检查各个元素
            for element_type_key, element_values in work_elements.items():
                for element_value in element_values:
                    if isinstance(element_value, str) and len(element_value) > 10:
                        similarity = self._calculate_text_similarity(text, element_value)
                        
                        if similarity >= self.risk_thresholds['medium']:
                            risk_id = f"text_similarity_{hashlib.md5(text[:20].encode()).hexdigest()[:8]}"
                            
                            risk = CopyrightRisk(
                                risk_id=risk_id,
                                risk_level="high" if similarity > 0.7 else "medium",
                                risk_type=element_type,
                                risk_description=f"文本与作品'{work.get('title')}'的{element_type_key}相似度过高",
                                confidence=similarity,
                                similarity_score=similarity,
                                source_element=element_value[:100],
                                potential_source=work.get("title", "未知作品"),
                                original_element=text[:100],
                                suggested_modification="重写文本，改变表达方式和结构",
                                modification_examples=self._generate_text_variations(text),
                                legal_basis="文本相似度超过50%可能构成侵权"
                            )
                            risks.append(risk)
        
        return risks
    
    def _analyze_character_appearance(self, appearance: str, character: Dict[str, Any]) -> List[CopyrightRisk]:
        """分析角色外貌"""
        risks = []
        
        # 检查标志性特征
        for trait, elements in self.sensitive_patterns['patterns']['character_traits'].items():
            for element in elements:
                if element in appearance:
                    risk_id = f"character_trait_{hashlib.md5(element.encode()).hexdigest()[:8]}"
                    
                    risk = CopyrightRisk(
                        risk_id=risk_id,
                        risk_level="high",
                        risk_type="character_appearance",
                        risk_description=f"角色外貌包含标志性特征: {element}",
                        confidence=0.8,
                        similarity_score=0.7,
                        source_element=element,
                        potential_source="著名作品",
                        original_element=appearance,
                        suggested_modification="重新设计外貌特征，创造独特形象",
                        modification_examples=self._generate_appearance_variations(appearance, element),
                        legal_basis="使用独创的标志性特征可能构成侵权"
                    )
                    risks.append(risk)
        
        return risks
    
    def _analyze_character_background(self, background: str, character: Dict[str, Any]) -> List[CopyrightRisk]:
        """分析角色背景"""
        risks = []
        
        # 检查常见背景设定
        background_lower = background.lower()
        
        common_backgrounds = [
            "孤儿", "转世", "穿越", "重生", "天才", "废柴",
            "被退婚", "被家族抛弃", "隐藏身份", "私生子"
        ]
        
        for bg in common_backgrounds:
            if bg in background_lower:
                # 常见背景风险较低
                risk_id = f"common_background_{hashlib.md5(bg.encode()).hexdigest()[:8]}"
                
                risk = CopyrightRisk(
                    risk_id=risk_id,
                    risk_level="low",
                    risk_type="character_background",
                    risk_description=f"使用常见背景设定: {bg}",
                    confidence=0.6,
                    similarity_score=0.5,
                    source_element=bg,
                    potential_source="常见设定",
                    original_element=background,
                    suggested_modification="为常见背景添加独特细节或反转",
                    modification_examples=self._generate_background_variations(background, bg),
                    legal_basis="常见设定通常不具独创性"
                )
                risks.append(risk)
        
        return risks
    
    def _analyze_character_abilities(self, abilities: str, character: Dict[str, Any]) -> List[CopyrightRisk]:
        """分析角色能力"""
        risks = []
        
        # 检查著名能力系统
        for system_name, system_info in self.sensitive_patterns['patterns']['magic_systems'].items():
            for element in system_info['elements']:
                if element in abilities:
                    risk_id = f"ability_system_{hashlib.md5(element.encode()).hexdigest()[:8]}"
                    
                    risk = CopyrightRisk(
                        risk_id=risk_id,
                        risk_level=system_info.get('risk', 'high'),
                        risk_type="character_ability",
                        risk_description=f"使用著名能力系统元素: {element}",
                        confidence=0.7,
                        similarity_score=0.6,
                        source_element=element,
                        potential_source=system_name,
                        original_element=abilities,
                        suggested_modification="重新设计能力系统，创造独特体系",
                        modification_examples=self._generate_ability_variations(abilities, element),
                        legal_basis="独创的能力系统受版权保护"
                    )
                    risks.append(risk)
        
        return risks
    
    def _analyze_scene(self, scene: Any, check_level: str) -> List[CopyrightRisk]:
        """分析场景"""
        risks = []
        if isinstance(scene, dict):
            # 检查场景描述
            description = scene.get("description", "")
            if description:
                description_risks = self._analyze_text(description, "scene_description", "quick")
                risks.extend(description_risks)
            
            # 检查视觉元素
            visual_elements = scene.get("visual_elements", [])
            for element in visual_elements:
                element_risks = self._analyze_visual_element(element, check_level)
                risks.extend(element_risks)
        elif isinstance(scene, str):
            text_risks = self._analyze_text(scene, "scene", check_level)
            risks.extend(text_risks)
        return risks
    
    def _analyze_dialogue(self, dialogue: Any, check_level: str) -> List[CopyrightRisk]:
        """分析对话"""
        risks = []
        if isinstance(dialogue, dict):
            # 检查对话文本
            text = dialogue.get("text", "")
            if text:
                # 检查著名台词
                for quote_id, quote in self.sensitive_patterns['patterns']['famous_dialogues'].items():
                    similarity = self._calculate_text_similarity(text, quote)
                    
                    if similarity >= self.risk_thresholds['high']:
                        risk_id = f"famous_dialogue_{hashlib.md5(text.encode()).hexdigest()[:8]}"
                        
                        risk = CopyrightRisk(
                            risk_id=risk_id,
                            risk_level="high",
                            risk_type="dialogue",
                            risk_description=f"对话与著名台词高度相似",
                            confidence=similarity,
                            similarity_score=similarity,
                            source_element=quote,
                            potential_source=quote_id,
                            original_element=text,
                            suggested_modification="重写对话，保持意思但改变表达方式",
                            modification_examples=self._generate_dialogue_variations(text),
                            legal_basis="独创的著名台词受版权保护"
                        )
                        risks.append(risk)
        elif isinstance(dialogue, str):
            text_risks = self._analyze_text(dialogue, "dialogue", check_level)
            risks.extend(text_risks)
        return risks
    
    def _analyze_plot(self, plot: str, check_level: str) -> List[CopyrightRisk]:
        """分析情节"""
        risks = []
        
        # 检查情节原型
        for archetype_name, archetype_info in self.sensitive_patterns['patterns']['plot_archetypes'].items():
            pattern_score = 0
            matched_patterns = []
            
            for pattern in archetype_info['pattern']:
                if pattern in plot:
                    pattern_score += 1
                    matched_patterns.append(pattern)
            
            if pattern_score >= 3:  # 匹配多个模式
                match_ratio = pattern_score / len(archetype_info['pattern'])
                
                risk_id = f"plot_archetype_{hashlib.md5(archetype_name.encode()).hexdigest()[:8]}"
                
                risk = CopyrightRisk(
                    risk_id=risk_id,
                    risk_level=archetype_info.get('risk', 'low'),
                    risk_type="plot_structure",
                    risk_description=f"情节与'{archetype_name}'原型高度相似",
                    confidence=match_ratio,
                    similarity_score=match_ratio,
                    source_element=archetype_name,
                    potential_source="常见情节原型",
                    original_element=f"匹配模式: {', '.join(matched_patterns)}",
                    suggested_modification="为常见情节原型添加独特转折或细节",
                    modification_examples=self._generate_plot_variations(plot, matched_patterns),
                    legal_basis="情节原型通常不受版权保护，但过度相似可能有问题"
                )
                risks.append(risk)
        
        return risks
    
    def _analyze_world_setting(self, world: str, check_level: str) -> List[CopyrightRisk]:
        """分析世界观设定"""
        risks = []
        
        # 检查著名世界观
        for world_name, world_info in self.sensitive_patterns['patterns']['world_settings'].items():
            element_score = 0
            matched_elements = []
            
            for element in world_info['elements']:
                if element in world:
                    element_score += 1
                    matched_elements.append(element)
            
            if element_score >= 2:  # 匹配多个元素
                match_ratio = element_score / len(world_info['elements'])
                
                risk_id = f"world_setting_{hashlib.md5(world_name.encode()).hexdigest()[:8]}"
                
                risk = CopyrightRisk(
                    risk_id=risk_id,
                    risk_level=world_info.get('risk', 'medium'),
                    risk_type="world_setting",
                    risk_description=f"世界观与'{world_name}'设定高度相似",
                    confidence=match_ratio,
                    similarity_score=match_ratio,
                    source_element=world_name,
                    potential_source=world_name,
                    original_element=f"匹配元素: {', '.join(matched_elements)}",
                    suggested_modification="重新设计世界观，创造独特设定",
                    modification_examples=self._generate_world_variations(world, matched_elements),
                    legal_basis="独创的世界观设定受版权保护"
                )
                risks.append(risk)
        
        return risks
    
    def _analyze_magic_system(self, magic: str, check_level: str) -> List[CopyrightRisk]:
        """分析魔法系统"""
        risks = []
        
        # 检查著名魔法系统
        for system_name, system_info in self.sensitive_patterns['patterns']['magic_systems'].items():
            element_score = 0
            matched_elements = []
            
            for element in system_info['elements']:
                if element in magic:
                    element_score += 1
                    matched_elements.append(element)
            
            if element_score >= 2:  # 匹配多个元素
                match_ratio = element_score / len(system_info['elements'])
                
                risk_id = f"magic_system_{hashlib.md5(system_name.encode()).hexdigest()[:8]}"
                
                risk = CopyrightRisk(
                    risk_id=risk_id,
                    risk_level=system_info.get('risk', 'high'),
                    risk_type="magic_system",
                    risk_description=f"魔法系统与'{system_name}'高度相似",
                    confidence=match_ratio,
                    similarity_score=match_ratio,
                    source_element=system_name,
                    potential_source=system_name,
                    original_element=f"匹配元素: {', '.join(matched_elements)}",
                    suggested_modification="重新设计魔法系统，创造独特规则",
                    modification_examples=self._generate_magic_variations(magic, matched_elements),
                    legal_basis="独创的魔法系统受版权保护"
                )
                risks.append(risk)
        
        return risks
    
    def _perform_deep_check(self, content: Dict[str, Any], content_type: str) -> List[CopyrightRisk]:
        """执行深度检查"""
        risks = []
        
        # 转换为完整文本
        content_text = self._content_to_text(content, content_type)
        
        if len(content_text) < 100:  # 文本太短
            return risks
        
        # 使用深度学习模型进行语义相似度检查
        if self.similarity_model and USE_TRANSFORMERS:
            try:
                semantic_risks = self._check_semantic_similarity(content_text, "content")
                risks.extend(semantic_risks)
            except Exception as e:
                logger.error(f"语义相似度检查失败: {e}")
        
        # 检查情节结构
        if content_type in ["novel", "script"]:
            structure_risks = self._check_structure_similarity(content, content_type)
            risks.extend(structure_risks)
        
        return risks
    
    def _perform_online_check(self, content: Dict[str, Any], content_type: str) -> List[CopyrightRisk]:
        """执行在线检查"""
        risks = []
        
        # 注意：在线检查需要网络连接，且可能受速率限制
        # 这里只实现基本框架
        
        try:
            # 检查标题
            title = content.get("title", "")
            if title:
                online_risks = self._check_online_similarity(title, "title")
                risks.extend(online_risks)
            
            # 检查关键片段
            if content_type == "novel":
                summary = content.get("summary", "")
                if summary and len(summary) > 50:
                    online_risks = self._check_online_similarity(summary[:200], "summary")
                    risks.extend(online_risks)
        except Exception as e:
            logger.error(f"在线检查失败: {e}")
        
        return risks
    
    def _summarize_risks(self, risks: List[CopyrightRisk]) -> Dict[str, Any]:
        """汇总风险"""
        if not risks:
            return {
                "overall_risk": "info",
                "risk_counts": {"critical": 0, "high": 0, "medium": 0, "low": 0, "info": 0},
                "highest_risk": "none",
                "total_risks": 0,
                "action_required": False
            }
        
        # 统计风险等级
        risk_counts = {level: 0 for level in ["critical", "high", "medium", "low", "info"]}
        
        for risk in risks:
            risk_counts[risk.risk_level] += 1
        
        # 确定最高风险
        risk_order = ["critical", "high", "medium", "low", "info"]
        highest_risk = "info"
        
        for level in risk_order:
            if risk_counts[level] > 0:
                highest_risk = level
                break
        
        # 确定是否需要行动
        action_required = any(risk.is_action_required() for risk in risks)
        
        return {
            "overall_risk": highest_risk,
            "risk_counts": risk_counts,
            "highest_risk": highest_risk,
            "total_risks": len(risks),
            "action_required": action_required
        }
    
    def _generate_suggested_actions(self, risks: List[CopyrightRisk]) -> List[Dict[str, Any]]:
        """生成建议行动"""
        actions = []
        
        # 按优先级排序
        sorted_risks = sorted(risks, key=lambda x: x.get_priority())
        
        for risk in sorted_risks:
            action = {
                "priority": risk.get_priority(),
                "risk_level": risk.risk_level,
                "risk_type": risk.risk_type,
                "description": risk.risk_description,
                "suggestion": risk.suggested_modification,
                "examples": risk.modification_examples[:3] if risk.modification_examples else [],
                "requires_action": risk.is_action_required()
            }
            actions.append(action)
        
        return actions
    
    def _calculate_compliance_score(self, risks: List[CopyrightRisk]) -> Dict[str, Any]:
        """计算合规分数"""
        if not risks:
            return {
                "score": 100,
                "grade": "A+",
                "status": "完全合规"
            }
        
        # 计算基础分
        base_score = 100
        
        # 根据风险等级扣分
        penalty_weights = {
            "critical": 30,
            "high": 20,
            "medium": 10,
            "low": 5,
            "info": 1
        }
        
        total_penalty = 0
        for risk in risks:
            total_penalty += penalty_weights.get(risk.risk_level, 0)
        
        # 计算最终分数
        final_score = max(0, base_score - total_penalty)
        
        # 确定等级
        if final_score >= 90:
            grade = "A"
            status = "优秀"
        elif final_score >= 80:
            grade = "B"
            status = "良好"
        elif final_score >= 70:
            grade = "C"
            status = "一般"
        elif final_score >= 60:
            grade = "D"
            status = "需改进"
        else:
            grade = "F"
            status = "高风险"
        
        return {
            "score": final_score,
            "grade": grade,
            "status": status,
            "base_score": base_score,
            "total_penalty": total_penalty
        }
    
    def _save_detection_record(self, content_hash: str, content_type: str, result: Dict[str, Any]):
        """保存检测记录"""
        try:
            self.cursor.execute("""
                INSERT INTO detection_records
                (content_hash, content_type, risk_summary, total_risks, highest_risk)
                VALUES (?, ?, ?, ?, ?)
            """, (
                content_hash,
                content_type,
                json.dumps(result['risk_summary']),
                result['total_risks'],
                result['risk_summary']['highest_risk']
            ))
            
            self.conn.commit()
            
        except Exception as e:
            logger.error(f"保存检测记录失败: {e}")
    
    def _extract_content_text(self, content: Dict[str, Any], content_type: str) -> str:
        """提取内容文本"""
        if content_type == "novel":
            return content.get('content', '') or content.get('text', '')
        elif content_type == "character":
            return ' '.join([
                content.get('name', ''),
                content.get('description', ''),
                ' '.join(content.get('traits', []))
            ])
        elif content_type == "dialogue":
            return content.get('content', '') or content.get('text', '')
        elif content_type == "scene":
            return ' '.join([
                content.get('description', ''),
                ' '.join(content.get('dialogues', []))
            ])
        elif content_type == "visual":
            return content.get('description', '') or content.get('prompt', '')
        else:
            return str(content)
    
    def _detect_sensitive_patterns(self, content: str) -> List[CopyrightRisk]:
        """检测敏感模式"""
        risks = []
        
        # 检测著名台词
        for quote_id, quote in self.sensitive_patterns['patterns']['famous_dialogues'].items():
            if quote in content:
                risk = CopyrightRisk(
                    risk_id=f"risk_quote_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                    risk_level='medium',
                    risk_type='dialogue',
                    risk_description=f'使用了可能受版权保护的著名台词: {quote}',
                    confidence=0.7,
                    similarity_score=0.6,
                    source_element=quote,
                    potential_source=quote_id,
                    original_element=content,
                    suggested_modification='修改台词或获得授权',
                    modification_examples=[
                        '使用原创台词',
                        '对现有台词进行显著修改',
                        '获得版权方授权'
                    ]
                )
                risks.append(risk)
        
        # 检测视觉风格
        for style_name, style_elements in self.sensitive_patterns['patterns']['visual_styles'].items():
            for element in style_elements:
                if element in content:
                    risk = CopyrightRisk(
                        risk_id=f"risk_visual_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                        risk_level='low',
                        risk_type='visual',
                        risk_description=f'使用了可能受版权保护的视觉风格元素: {element}',
                        confidence=0.5,
                        similarity_score=0.4,
                        source_element=element,
                        potential_source=style_name,
                        original_element=content,
                        suggested_modification='修改视觉风格或获得授权',
                        modification_examples=[
                            '创建原创视觉风格',
                            '对现有风格进行显著修改',
                            '获得版权方授权'
                        ]
                    )
                    risks.append(risk)
        
        # 检测套路模式
        for trope_name, trope_info in self.sensitive_patterns['patterns']['trope_patterns'].items():
            for pattern in trope_info['pattern']:
                if pattern in content:
                    risk = CopyrightRisk(
                        risk_id=f"risk_trope_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                        risk_level=trope_info['risk'],
                        risk_type='trope',
                        risk_description=f'使用了可能受版权保护的套路模式: {pattern}',
                        confidence=0.4,
                        similarity_score=0.3,
                        source_element=pattern,
                        potential_source=trope_name,
                        original_element=content,
                        suggested_modification='修改套路模式或获得授权',
                        modification_examples=[
                            '创建原创套路',
                            '对现有套路进行显著修改',
                            '获得版权方授权'
                        ]
                    )
                    risks.append(risk)
        
        return risks
    
    def _check_against_copyright_database(self, content: str) -> List[CopyrightRisk]:
        """检查与版权数据库的相似度"""
        risks = []
        
        for work in self.copyright_database.get('works', []):
            # 检查角色
            for character in work.get('elements', {}).get('characters', []):
                if character in content:
                    risk = CopyrightRisk(
                        risk_id=f"risk_db_char_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                        risk_level='high',
                        risk_type='character',
                        risk_description=f'使用了可能受版权保护的角色: {character} (来自{work.get("title")})',
                        confidence=0.9,
                        similarity_score=0.8,
                        source_element=character,
                        potential_source=work.get('title'),
                        original_element=content,
                        suggested_modification='修改角色名称或获得授权',
                        modification_examples=[
                            '使用原创角色名称',
                            '对现有角色进行显著修改',
                            '获得版权方授权'
                        ]
                    )
                    risks.append(risk)
            
            # 检查世界观元素
            for world_element in work.get('elements', {}).get('world', []):
                if world_element in content:
                    risk = CopyrightRisk(
                        risk_id=f"risk_db_world_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                        risk_level='medium',
                        risk_type='setting',
                        risk_description=f'使用了可能受版权保护的世界观元素: {world_element} (来自{work.get("title")})',
                        confidence=0.7,
                        similarity_score=0.6,
                        source_element=world_element,
                        potential_source=work.get('title'),
                        original_element=content,
                        suggested_modification='修改世界观设定或获得授权',
                        modification_examples=[
                            '创建原创世界观',
                            '对现有设定进行显著修改',
                            '获得版权方授权'
                        ]
                    )
                    risks.append(risk)
        
        return risks
    
    def check_copyright(self, content: str, reference_content: str, content_type: str = 'text') -> Dict[str, Any]:
        """
        检查版权风险
        
        Args:
            content: 待检查的内容
            reference_content: 参考内容
            content_type: 内容类型
        
        Returns:
            版权检查结果
        """
        # 生成内容哈希用于缓存
        content_hash = hashlib.md5((content + reference_content + content_type).encode()).hexdigest()
        
        # 检查缓存
        if self.detection_config['cache_results'] and content_hash in self.cache:
            logger.info("从缓存获取检查结果")
            return self.cache[content_hash]
        
        # 基本检查
        if not content or len(content) < self.detection_config['min_text_length']:
            result = {
                'copyright_status': '安全',
                'issues': [],
                'similarity': 0.0,
                'risks': [],
                'recommendations': ['内容长度不足，无需检查']
            }
            if self.detection_config['cache_results']:
                self.cache[content_hash] = result
            return result
        
        # 检测版权声明
        issues = self._detect_copyright_statements(content, content_type)
        
        # 计算相似度
        similarity = self._calculate_similarity(content, reference_content)
        
        # 检测风险
        risks = self._detect_risks(content, reference_content, similarity)
        
        # 生成建议
        recommendations = self._generate_recommendations(issues, risks, similarity)
        
        # 确定版权状态
        copyright_status = self._determine_copyright_status(risks, similarity)
        
        # 记录检测结果
        self._record_detection(content_hash, content_type, risks, copyright_status)
        
        result = {
            'copyright_status': copyright_status,
            'issues': issues,
            'similarity': similarity,
            'risks': [risk.to_dict() for risk in risks],
            'recommendations': recommendations
        }
        
        # 缓存结果
        if self.detection_config['cache_results']:
            self.cache[content_hash] = result
        
        return result
    
    def _detect_copyright_statements(self, content: str, content_type: str) -> List[str]:
        """检测版权声明"""
        issues = []
        
        # 检测版权声明
        copyright_patterns = [
            r'(版权|著作权|©|Copyright|All rights reserved)',
            r'(引用|转载|摘录|来源于|来自)',
            r'(未经授权|禁止转载|版权所有)'
        ]
        for pattern in copyright_patterns:
            if re.search(pattern, content):
                issues.append(f'检测到版权声明: {pattern}')
        
        # 检测商标术语
        trademark_patterns = [
            r'\b(可口可乐|麦当劳|肯德基|星巴克|苹果|微软|谷歌)\b',
            r'\b(漫威|DC|迪士尼|皮克斯|梦工厂)\b'
        ]
        for pattern in trademark_patterns:
            if re.search(pattern, content):
                issues.append(f'检测到可能的商标术语')
        
        # 检测角色名称
        for char_id, char_info in self.sensitive_patterns['patterns']['character_names'].items():
            if char_info['name'] in content:
                issues.append(f'检测到可能的版权角色名称: {char_info["name"]} (来自{char_info["work"]})')
        
        # 检测角色特征
        for trait_name, trait_elements in self.sensitive_patterns['patterns']['character_traits'].items():
            for element in trait_elements:
                if element in content:
                    issues.append(f'检测到可能的版权角色特征: {element}')
        
        # 检测著名对话
        for quote_id, quote in self.sensitive_patterns['patterns']['famous_dialogues'].items():
            if quote in content:
                issues.append(f'检测到可能的版权对话: {quote}')
        
        return issues
    
    def _calculate_similarity(self, text1: str, text2: str) -> float:
        """计算文本相似度"""
        if not text1 or not text2:
            return 0.0
        
        # 使用深度学习模型计算相似度
        if USE_TRANSFORMERS and self.similarity_model:
            try:
                return self._calculate_deep_similarity(text1, text2)
            except Exception as e:
                logger.error(f"深度学习相似度计算失败: {e}")
                # 回退到传统方法
        
        # 传统方法
        return self._calculate_traditional_similarity(text1, text2)
    
    def _calculate_deep_similarity(self, text1: str, text2: str) -> float:
        """使用深度学习模型计算相似度"""
        tokenizer = self.similarity_model['tokenizer']
        model = self.similarity_model['model']
        
        # 编码文本
        inputs1 = tokenizer(text1, return_tensors='pt', padding=True, truncation=True, max_length=512)
        inputs2 = tokenizer(text2, return_tensors='pt', padding=True, truncation=True, max_length=512)
        
        # 获取嵌入
        with torch.no_grad():
            outputs1 = model(**inputs1)
            outputs2 = model(**inputs2)
        
        # 使用[CLS] token的嵌入
        emb1 = outputs1.last_hidden_state[:, 0, :].numpy()
        emb2 = outputs2.last_hidden_state[:, 0, :].numpy()
        
        # 计算余弦相似度
        similarity = np.dot(emb1, emb2.T) / (np.linalg.norm(emb1) * np.linalg.norm(emb2))
        
        return float(similarity[0][0])
    
    def _calculate_traditional_similarity(self, text1: str, text2: str) -> float:
        """使用传统方法计算相似度"""
        # 分词
        words1 = set([word for word in jieba.cut(text1) if word not in self.stopwords and len(word) > 1])
        words2 = set([word for word in jieba.cut(text2) if word not in self.stopwords and len(word) > 1])
        
        if not words1 and not words2:
            return 1.0
        
        common_words = words1 & words2
        total_words = words1 | words2
        
        return len(common_words) / len(total_words) if total_words else 0.0
    
    def _detect_risks(self, content: str, reference_content: str, similarity: float) -> List[CopyrightRisk]:
        """检测版权风险"""
        risks = []
        
        # 根据相似度确定风险等级
        risk_level = self._get_risk_level(similarity)
        
        if risk_level != 'info':
            # 提取关键词
            content_keywords = self._extract_keywords(content)
            reference_keywords = self._extract_keywords(reference_content)
            
            # 计算关键词相似度
            keyword_similarity = self._calculate_keyword_similarity(content_keywords, reference_keywords)
            
            # 创建风险对象
            risk = CopyrightRisk(
                risk_id=f"risk_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                risk_level=risk_level,
                risk_type='content',
                risk_description=f'内容与参考内容相似度较高',
                confidence=similarity,
                similarity_score=similarity,
                source_element=content[:100] + '...' if len(content) > 100 else content,
                potential_source=reference_content[:100] + '...' if len(reference_content) > 100 else reference_content,
                original_element=content,
                suggested_modification='修改内容以降低相似度',
                modification_examples=[
                    '重新组织语言表达',
                    '添加原创内容',
                    '改变叙述角度',
                    '使用不同的例子和比喻'
                ]
            )
            risks.append(risk)
        
        # 检测其他风险
        risks.extend(self._detect_other_risks(content))
        
        return risks
    
    def _get_risk_level(self, similarity: float) -> str:
        """根据相似度获取风险等级"""
        for level, threshold in sorted(self.risk_thresholds.items(), key=lambda x: x[1], reverse=True):
            if similarity >= threshold:
                return level
        return 'info'
    
    def _extract_keywords(self, text: str) -> List[str]:
        """提取关键词"""
        try:
            keywords = jieba.analyse.extract_tags(text, topK=20, withWeight=False)
            return keywords
        except Exception as e:
            logger.error(f"关键词提取失败: {e}")
            return []
    
    def _calculate_keyword_similarity(self, keywords1: List[str], keywords2: List[str]) -> float:
        """计算关键词相似度"""
        if not keywords1 and not keywords2:
            return 1.0
        
        common_keywords = set(keywords1) & set(keywords2)
        total_keywords = set(keywords1) | set(keywords2)
        
        return len(common_keywords) / len(total_keywords) if total_keywords else 0.0
    
    def _detect_other_risks(self, content: str) -> List[CopyrightRisk]:
        """检测其他版权风险"""
        risks = []
        
        # 检测角色名称风险
        for char_id, char_info in self.sensitive_patterns['patterns']['character_names'].items():
            if char_info['name'] in content:
                risk = CopyrightRisk(
                    risk_id=f"risk_char_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                    risk_level=char_info['risk'],
                    risk_type='character',
                    risk_description=f'使用了可能受版权保护的角色名称: {char_info["name"]} (来自{char_info["work"]})',
                    confidence=0.9 if char_info['risk'] == 'high' else 0.7,
                    similarity_score=0.8 if char_info['risk'] == 'high' else 0.6,
                    source_element=char_info['name'],
                    potential_source=char_info['work'],
                    original_element=content,
                    suggested_modification='修改角色名称或获得授权',
                    modification_examples=[
                        '使用原创角色名称',
                        '对现有角色进行显著修改',
                        '获得版权方授权'
                    ]
                )
                risks.append(risk)
        
        # 检测世界观设定风险
        for world_id, world_info in self.sensitive_patterns['patterns']['world_settings'].items():
            for element in world_info['elements']:
                if element in content:
                    risk = CopyrightRisk(
                        risk_id=f"risk_world_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                        risk_level=world_info['risk'],
                        risk_type='setting',
                        risk_description=f'使用了可能受版权保护的世界观元素: {element}',
                        confidence=0.8 if world_info['risk'] == 'high' else 0.5,
                        similarity_score=0.7 if world_info['risk'] == 'high' else 0.4,
                        source_element=element,
                        potential_source=world_id,
                        original_element=content,
                        suggested_modification='修改世界观设定或获得授权',
                        modification_examples=[
                            '创建原创世界观',
                            '对现有设定进行显著修改',
                            '获得版权方授权'
                        ]
                    )
                    risks.append(risk)
        
        # 检测魔法系统风险
        for system_id, system_info in self.sensitive_patterns['patterns']['magic_systems'].items():
            for element in system_info['elements']:
                if element in content:
                    risk = CopyrightRisk(
                        risk_id=f"risk_magic_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                        risk_level=system_info['risk'],
                        risk_type='magic',
                        risk_description=f'使用了可能受版权保护的魔法系统元素: {element}',
                        confidence=0.9 if system_info['risk'] == 'high' else 0.6,
                        similarity_score=0.8 if system_info['risk'] == 'high' else 0.5,
                        source_element=element,
                        potential_source=system_id,
                        original_element=content,
                        suggested_modification='修改魔法系统或获得授权',
                        modification_examples=[
                            '创建原创魔法系统',
                            '对现有系统进行显著修改',
                            '获得版权方授权'
                        ]
                    )
                    risks.append(risk)
        
        return risks
    
    def _generate_recommendations(self, issues: List[str], risks: List[CopyrightRisk], similarity: float) -> List[str]:
        """生成建议"""
        recommendations = []
        
        if issues:
            recommendations.append('移除或修改版权声明')
            recommendations.append('添加适当的引用和来源说明')
        
        if similarity > 0.7:
            recommendations.append('大幅修改内容以降低相似度')
            recommendations.append('增加原创内容和独特视角')
        elif similarity > 0.5:
            recommendations.append('修改相似部分，增加原创元素')
        
        # 根据风险类型生成建议
        for risk in risks:
            if risk.is_action_required():
                recommendations.append(risk.suggested_modification)
        
        if not recommendations:
            recommendations.append('内容未检测到版权问题')
        
        return recommendations
    
    def _determine_copyright_status(self, risks: List[CopyrightRisk], similarity: float) -> str:
        """确定版权状态"""
        if any(risk.is_action_required() for risk in risks):
            return '风险'
        elif similarity > 0.7:
            return '风险'
        elif similarity > 0.5:
            return '注意'
        else:
            return '安全'
    
    def _record_detection(self, content_hash: str, content_type: str, risks: List[CopyrightRisk], copyright_status: str) -> None:
        """记录检测结果"""
        try:
            risk_summary = {
                'total_risks': len(risks),
                'highest_risk': max([r.risk_level for r in risks], default='info'),
                'risks': [r.to_dict() for r in risks]
            }
            
            self.cursor.execute('''
                INSERT INTO detection_records (content_hash, content_type, risk_summary, total_risks, highest_risk)
                VALUES (?, ?, ?, ?, ?)
            ''', (content_hash, content_type, json.dumps(risk_summary), len(risks), max([r.risk_level for r in risks], default='info')))
            
            self.conn.commit()
        except Exception as e:
            logger.error(f"记录检测结果失败: {e}")
    
    def add_copyright_content(self, content: str, source: str, content_type: str) -> Dict[str, Any]:
        """添加版权内容到数据库"""
        try:
            # 提取关键词和元素
            keywords = self._extract_keywords(content)
            elements = {
                'keywords': keywords,
                'content_type': content_type,
                'source': source
            }
            
            # 插入作品
            self.cursor.execute('''
                INSERT INTO copyrighted_works (title, author, work_type, description, elements, risk_level)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (source, 'unknown', content_type, content[:100], json.dumps(elements), 'medium'))
            
            work_id = self.cursor.lastrowid
            
            # 插入元素
            for keyword in keywords[:10]:  # 只插入前10个关键词
                self.cursor.execute('''
                    INSERT INTO copyrighted_elements (work_id, element_type, element_value, uniqueness_score, protection_level)
                    VALUES (?, ?, ?, ?, ?)
                ''', (work_id, 'keyword', keyword, 0.8, 'medium'))
            
            self.conn.commit()
            
            copyright_item = {
                'content': content,
                'source': source,
                'content_type': content_type,
                'added_at': datetime.now().isoformat(),
                'work_id': work_id
            }
            
            return {
                'status': 'success',
                'message': '版权内容已添加到数据库',
                'item': copyright_item
            }
        except Exception as e:
            logger.error(f"添加版权内容失败: {e}")
            return {
                'status': 'error',
                'message': f'添加版权内容失败: {e}'
            }
    
    def check_against_database(self, content: str, content_type: str) -> Dict[str, Any]:
        """检查内容是否与数据库中的版权内容相似"""
        matches = []
        
        try:
            # 查询数据库中的作品
            self.cursor.execute("SELECT id, title, elements FROM copyrighted_works WHERE work_type = ?", (content_type,))
            works = self.cursor.fetchall()
            
            for work in works:
                work_id, title, elements_json = work
                elements = json.loads(elements_json) if elements_json else {}
                
                # 计算相似度
                similarity = self._calculate_similarity(content, elements.get('keywords', []))
                
                if similarity > 0.7:
                    matches.append({
                        'source': title,
                        'similarity': similarity,
                        'work_id': work_id
                    })
            
            if matches:
                return {
                    'status': '风险',
                    'matches': matches,
                    'recommendations': ['内容与数据库中的版权内容相似，请检查']
                }
            else:
                return {
                    'status': '安全',
                    'matches': [],
                    'recommendations': ['内容未在数据库中找到匹配']
                }
        except Exception as e:
            logger.error(f"数据库检查失败: {e}")
            return {
                'status': 'error',
                'message': f'数据库检查失败: {e}'
            }
    
    def batch_check_copyright(self, content_list: List[str], reference_content: str, content_type: str = 'text') -> List[Dict[str, Any]]:
        """批量检查版权"""
        results = []
        for content in content_list:
            result = self.check_copyright(content, reference_content, content_type)
            results.append(result)
        return results
    
    def generate_copyright_report(self, content: str, reference_content: str, content_type: str = 'text') -> Dict[str, Any]:
        """生成版权检查报告"""
        check_result = self.check_copyright(content, reference_content, content_type)
        
        report = {
            'report_id': f"copyright_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            'timestamp': datetime.now().isoformat(),
            'content_type': content_type,
            'content_length': len(content),
            'reference_length': len(reference_content),
            'check_result': check_result,
            'risk_summary': {
                'total_risks': len(check_result.get('risks', [])),
                'highest_risk': max([r.get('risk_level') for r in check_result.get('risks', [])], default='info'),
                'action_required': any(r.get('risk_level') in ['high', 'critical'] for r in check_result.get('risks', []))
            },
            'recommendations': check_result.get('recommendations', []),
            'next_steps': self._generate_next_steps(check_result)
        }
        
        return report
    
    def _generate_next_steps(self, check_result: Dict[str, Any]) -> List[str]:
        """生成下一步操作建议"""
        next_steps = []
        
        if check_result.get('copyright_status') == '风险':
            next_steps.append('1. 详细分析风险内容')
            next_steps.append('2. 根据建议修改内容')
            next_steps.append('3. 重新进行版权检查')
            next_steps.append('4. 如必要，寻求法律建议')
        elif check_result.get('copyright_status') == '注意':
            next_steps.append('1. 检查相似内容')
            next_steps.append('2. 适当修改以降低风险')
            next_steps.append('3. 重新进行版权检查')
        else:
            next_steps.append('1. 保留检查报告')
            next_steps.append('2. 定期更新版权数据库')
            next_steps.append('3. 继续保持原创创作')
        
        return next_steps
    
    def get_detection_history(self, limit: int = 10) -> List[Dict[str, Any]]:
        """获取检测历史"""
        try:
            self.cursor.execute("""
                SELECT content_hash, content_type, risk_summary, total_risks, highest_risk, created_at
                FROM detection_records
                ORDER BY created_at DESC
                LIMIT ?
            """, (limit,))
            
            records = []
            for row in self.cursor.fetchall():
                record = {
                    "content_hash": row[0],
                    "content_type": row[1],
                    "risk_summary": json.loads(row[2]),
                    "total_risks": row[3],
                    "highest_risk": row[4],
                    "created_at": row[5]
                }
                records.append(record)
            
            return records
            
        except Exception as e:
            logger.error(f"获取检测历史失败: {e}")
            return []
    
    def add_copyrighted_work(self, work_data: Dict[str, Any]) -> bool:
        """添加版权作品到数据库"""
        try:
            self.cursor.execute("""
                INSERT INTO copyrighted_works
                (title, author, publisher, year, country, work_type, description, elements, risk_level)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                work_data.get("title"),
                work_data.get("author"),
                work_data.get("publisher"),
                work_data.get("year"),
                work_data.get("country"),
                work_data.get("work_type"),
                work_data.get("description"),
                json.dumps(work_data.get("elements", {})),
                work_data.get("risk_level", "medium")
            ))
            
            work_id = self.cursor.lastrowid
            
            # 添加元素
            elements = work_data.get("elements", {})
            for element_type, element_values in elements.items():
                if isinstance(element_values, list):
                    for value in element_values:
                        if isinstance(value, str):
                            self.cursor.execute("""
                                INSERT INTO copyrighted_elements (work_id, element_type, element_value)
                                VALUES (?, ?, ?)
                            """, (work_id, element_type, value))
            
            self.conn.commit()
            return True
            
        except Exception as e:
            logger.error(f"添加版权作品失败: {e}")
            return False
    
    def clear_cache(self):
        """清空缓存"""
        self.cache.clear()
        logger.info("缓存已清空")
    
    def close(self):
        """关闭资源"""
        try:
            self.conn.close()
            logger.info("数据库连接已关闭")
        except:
            pass
    
    def __del__(self):
        """析构函数"""
        self.close()

def example_usage():
    """示例：完整的使用流程"""
    
    # 1. 初始化版权检测器
    checker = CopyrightChecker()
    
    # 2. 示例内容
    example_content = {
        "title": "火影之路",
        "summary": "一个名叫漩涡鸣仁的少年，梦想成为最强的火影。他体内封印着强大的九尾之力。",
        "characters": [
            {
                "name": "漩涡鸣仁",
                "appearance": "金发碧眼，脸上有六道胡须，体内封印着九尾",
                "abilities": "掌握强大的查克拉"
            }
        ],
        "plot": "平凡的少年开始冒险，遇见导师，历经考验，最终战斗",
        "world_setting": "这是一个忍者的世界，有五大忍村",
        "magic_system": "使用查克拉施展忍术，有各种血继限界"
    }
    
    print("=" * 80)
    print("版权检查示例")
    print("=" * 80)
    
    # 3. 执行版权检查
    print("\n[步骤1] 执行版权检查...")
    result = checker.check_copyright_risk(example_content, "novel", "standard")
    
    print(f"\n检查完成！发现 {result['total_risks']} 个风险")
    print(f"最高风险等级: {result['risk_summary']['highest_risk']}")
    if isinstance(result['compliance_score'], dict):
        print(f"合规分数: {result['compliance_score']['score']} ({result['compliance_score']['grade']} - {result['compliance_score']['status']})")
    else:
        print(f"合规分数: {result['compliance_score']:.2f}")
    
    # 4. 显示详细风险
    if result['detailed_risks']:
        print("\n[步骤2] 详细风险列表:")
        for i, risk in enumerate(result['detailed_risks'], 1):
            print(f"\n  风险 {i}:")
            print(f"    等级: {risk['risk_level']}")
            print(f"    类型: {risk['risk_type']}")
            print(f"    描述: {risk['risk_description']}")
            print(f"    置信度: {risk['confidence']:.2f}")
            print(f"    建议: {risk['suggested_modification']}")
    
    # 5. 显示建议行动
    if result['suggested_actions']:
        print("\n[步骤3] 建议行动:")
        for i, action in enumerate(result['suggested_actions'], 1):
            if isinstance(action, dict):
                print(f"\n  行动 {i} (优先级: {action.get('priority', 'N/A')}):")
                print(f"    风险等级: {action.get('risk_level', 'N/A')}")
                print(f"    风险类型: {action.get('risk_type', 'N/A')}")
                print(f"    描述: {action.get('description', 'N/A')}")
                print(f"    建议: {action.get('suggestion', 'N/A')}")
                if action.get('examples'):
                    print(f"    示例: {', '.join(action.get('examples', []))}")
                print(f"    需要行动: {'是' if action.get('requires_action', False) else '否'}")
            else:
                print(f"  {i}. {action}")
    
    # 6. 生成变体示例
    print("\n[步骤4] 生成内容变体示例:")
    
    # 标题变体
    title_vars = checker._generate_title_variations(example_content['title'])
    print(f"\n  标题变体:")
    for var in title_vars[:3]:
        print(f"    - {var}")
    
    # 角色名变体
    if example_content['characters']:
        char_name = example_content['characters'][0]['name']
        name_vars = checker._generate_name_variations(char_name)
        print(f"\n  角色名变体 ({char_name}):")
        for var in name_vars[:3]:
            print(f"    - {var}")
    
    # 7. 获取检测历史
    print("\n[步骤5] 获取检测历史:")
    history = checker.get_detection_history(5)
    print(f"  共找到 {len(history)} 条历史记录")
    
    # 8. 清空缓存
    print("\n[步骤6] 清空缓存...")
    checker.clear_cache()
    print("  缓存已清空")
    
    # 9. 关闭检测器
    print("\n[步骤7] 关闭检测器...")
    checker.close()
    print("  检测器已关闭")
    
    print("\n" + "=" * 80)
    print("示例完成！")
    print("=" * 80)

if __name__ == "__main__":
    import sys
    
    # 配置日志
    logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    
    # 检查是否指定运行示例
    if len(sys.argv) > 1 and sys.argv[1] == "example":
        print("运行完整示例...")
        example_usage()
    else:
        # 原来的简单测试
        print("运行简单测试（使用 'python copyright_checker.py example' 运行完整示例）")
        print("=" * 60)
        
        checker = CopyrightChecker()
        
        reference = "这是一段有版权的内容，版权所有。包含了一些受保护的元素和创意表达。"
        test_content = "这是一段有版权的内容，版权所有。包含了一些受保护的元素和创意表达。"
        
        result = checker.check_copyright(test_content, reference)
        print("版权检查结果:")
        print(json.dumps(result, ensure_ascii=False, indent=2))
        
        report = checker.generate_copyright_report(test_content, reference)
        print("\n版权检查报告:")
        print(json.dumps(report, ensure_ascii=False, indent=2))
        
        checker.close()
