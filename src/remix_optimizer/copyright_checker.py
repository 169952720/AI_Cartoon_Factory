"""
版权检测与规避 - 完整版
增加深度学习相似度检测、版权数据库查询、智能规避策略
"""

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
    
    def _load_famous_dialogues(self) -> Dict[str, Dict]:
        """加载著名对话"""
        return {
            "naruto": {
                "dialogues": ["我是要成为火影的男人！", "螺旋丸！", "影分身之术！"],
                "risk": "medium"
            },
            "one_piece": {
                "dialogues": ["我是要成为海贼王的男人！", "橡胶橡胶拳！"],
                "risk": "medium"
            },
            "star_wars": {
                "dialogues": ["愿原力与你同在", "我是你的父亲"],
                "risk": "medium"
            }
        }
    
    def _load_visual_styles(self) -> Dict[str, Dict]:
        """加载视觉风格"""
        return {
            "ghibli_style": {
                "elements": ["手绘风格", "细腻背景", "自然场景", "柔和色彩"],
                "risk": "low"
            },
            "manga_style": {
                "elements": ["大眼睛", "尖下巴", "夸张表情", "速度线"],
                "risk": "low"
            },
            "disney_style": {
                "elements": ["圆润造型", "鲜艳色彩", "拟人化", "歌舞元素"],
                "risk": "medium"
            }
        }
    
    def _load_trope_patterns(self) -> Dict[str, Dict]:
        """加载套路模式"""
        return {
            "training_montage": {
                "pattern": ["刻苦训练", "能力提升", "突破瓶颈", "测试实力"],
                "risk": "low"
            },
            "power_of_friendship": {
                "pattern": ["陷入危机", "伙伴集结", "友谊之力", "反败为胜"],
                "risk": "low"
            },
            "hidden_power": {
                "pattern": ["遇到强敌", "濒临绝境", "觉醒力量", "反杀敌人"],
                "risk": "low"
            }
        }
    
    def _load_copyright_database(self) -> Dict[str, Any]:
        """加载版权数据库"""
        try:
            # 从数据库加载
            self.cursor.execute("SELECT * FROM copyrighted_works")
            works = self.cursor.fetchall()
            
            database = {
                'works': [],
                'elements': {}
            }
            
            for work in works:
                work_dict = {
                    'id': work[0],
                    'title': work[1],
                    'author': work[2],
                    'publisher': work[3],
                    'year': work[4],
                    'country': work[5],
                    'work_type': work[6],
                    'description': work[7],
                    'elements': json.loads(work[8]) if work[8] else {},
                    'risk_level': work[9]
                }
                database['works'].append(work_dict)
            
            # 加载元素
            self.cursor.execute("SELECT * FROM copyrighted_elements")
            elements = self.cursor.fetchall()
            
            for element in elements:
                work_id = element[1]
                if work_id not in database['elements']:
                    database['elements'][work_id] = []
                
                element_dict = {
                    'id': element[0],
                    'element_type': element[2],
                    'element_value': element[3],
                    'uniqueness_score': element[4],
                    'protection_level': element[5]
                }
                database['elements'][work_id].append(element_dict)
            
            return database
        except Exception as e:
            logger.error(f"加载版权数据库失败: {e}")
            return {'works': [], 'elements': {}}
    
    def _load_stopwords(self) -> Set[str]:
        """加载停用词"""
        stopwords = set()
        try:
            # 加载通用停用词
            stopwords.update(['的', '了', '是', '在', '我', '有', '和', '就', '不', '人', '都', '一', '一个', '上', '也', '很', '到', '说', '要', '去', '你', '会', '着', '没有', '看', '好', '自己', '这'])
        except Exception as e:
            logger.error(f"加载停用词失败: {e}")
        return stopwords
    
    def _init_similarity_model(self):
        """初始化相似度检测模型"""
        if USE_TRANSFORMERS:
            try:
                tokenizer = AutoTokenizer.from_pretrained("hfl/chinese-roberta-wwm-ext")
                model = AutoModel.from_pretrained("hfl/chinese-roberta-wwm-ext")
                return {'tokenizer': tokenizer, 'model': model}
            except Exception as e:
                logger.error(f"初始化相似度模型失败: {e}")
                return None
        return None
    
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
        for work, dialogue_info in self.sensitive_patterns['patterns']['famous_dialogues'].items():
            for dialogue in dialogue_info['dialogues']:
                if dialogue in content:
                    issues.append(f'检测到可能的版权对话: {dialogue}')
        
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
    
    def close(self):
        """关闭数据库连接"""
        try:
            if hasattr(self, 'conn'):
                self.conn.close()
                logger.info("数据库连接已关闭")
        except Exception as e:
            logger.error(f"关闭数据库连接失败: {e}")

if __name__ == "__main__":
    # 配置日志
    logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    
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