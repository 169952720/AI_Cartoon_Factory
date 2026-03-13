#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
故事分析器
分析小说结构，提取关键信息
"""

import re
import json
import logging
from typing import Dict, List, Optional, Tuple, Set, Any
from collections import Counter
import jieba
import jieba.analyse

logger = logging.getLogger(__name__)

class StoryAnalyzer:
    """故事分析器"""
    
    def __init__(self):
        # 初始化结巴分词
        jieba.initialize()
        
        # 自定义词典（可扩展）
        self.custom_dict = {
            '修仙', '修真', '法宝', '丹药', '秘境', '宗门',
            '魔法', '斗气', '武魂', '魂环', '斗罗', '神界',
            '系统', '重生', '穿越', '无限', '主神', '轮回'
        }
        
        for word in self.custom_dict:
            jieba.add_word(word)
    
    def analyze_structure(self, content: str) -> Dict:
        """
        分析故事结构
        
        Args:
            content: 故事内容
            
        Returns:
            结构分析结果
        """
        logger.info("分析故事结构")
        
        try:
            # 分割段落
            paragraphs = self._split_paragraphs(content)
            
            # 提取关键信息
            characters = self._extract_characters(content)
            locations = self._extract_locations(content)
            time_periods = self._extract_time_periods(content)
            
            # 分析情感变化
            emotional_arc = self._analyze_emotional_arc(paragraphs)
            
            # 分析节奏
            pacing_analysis = self._analyze_pacing(paragraphs)
            
            # 提取关键事件
            key_events = self._extract_key_events(content)
            
            return {
                "paragraph_count": len(paragraphs),
                "word_count": len(content),
                "avg_paragraph_length": sum(len(p) for p in paragraphs) / max(len(paragraphs), 1),
                "characters": characters,
                "locations": locations,
                "time_periods": time_periods,
                "emotional_arc": emotional_arc,
                "pacing_analysis": pacing_analysis,
                "key_events": key_events,
                "genre_indicators": self._detect_genre(content)
            }
            
        except Exception as e:
            logger.error(f"故事结构分析异常: {e}")
            return {}
    
    def extract_key_scenes(self, content: str, count: int = 10) -> List[Dict]:
        """
        提取关键场景
        
        Args:
            content: 故事内容
            count: 提取场景数量
            
        Returns:
            关键场景列表
        """
        logger.info(f"提取关键场景（最多{count}个）")
        
        try:
            # 使用文本分割算法找出场景边界
            scenes = self._split_into_scenes(content)
            
            # 为每个场景评分
            scored_scenes = []
            for i, scene in enumerate(scenes):
                score = self._score_scene_importance(scene, i, len(scenes))
                
                scored_scenes.append({
                    "scene_id": f"scene_{i+1:03d}",
                    "content": scene,
                    "score": score,
                    "length": len(scene),
                    "character_mentions": self._count_character_mentions(scene),
                    "emotional_intensity": self._calculate_emotional_intensity(scene)
                })
            
            # 按分数排序
            scored_scenes.sort(key=lambda x: x["score"], reverse=True)
            
            # 只返回最重要的场景
            return scored_scenes[:count]
            
        except Exception as e:
            logger.error(f"提取关键场景异常: {e}")
            return []
    
    def analyze_characters(self, content: str) -> List[Dict]:
        """
        分析角色
        
        Args:
            content: 故事内容
            
        Returns:
            角色分析列表
        """
        logger.info("分析角色")
        
        try:
            # 提取角色名
            character_names = self._extract_character_names(content)
            
            characters = []
            for name in character_names[:20]:  # 最多分析20个角色
                char_analysis = self._analyze_character(content, name)
                if char_analysis:
                    characters.append(char_analysis)
            
            # 按出现频率排序
            characters.sort(key=lambda x: x.get("mention_count", 0), reverse=True)
            
            return characters
            
        except Exception as e:
            logger.error(f"角色分析异常: {e}")
            return []
    
    def generate_story_beat_sheet(self, content: str) -> Dict:
        """
        生成故事节奏表
        
        Args:
            content: 故事内容
            
        Returns:
            故事节奏表
        """
        logger.info("生成故事节奏表")
        
        try:
            # 将内容分为四部分（开端、发展、高潮、结局）
            parts = self._split_into_four_parts(content)
            
            beat_sheet = {
                "opening": self._analyze_story_part(parts[0], "开端"),
                "development": self._analyze_story_part(parts[1], "发展"),
                "climax": self._analyze_story_part(parts[2], "高潮"),
                "resolution": self._analyze_story_part(parts[3], "结局"),
                "total_length": len(content),
                "pacing_notes": self._generate_pacing_notes(parts)
            }
            
            return beat_sheet
            
        except Exception as e:
            logger.error(f"生成故事节奏表异常: {e}")
            return {}
    
    def _split_paragraphs(self, content: str) -> List[str]:
        """分割段落"""
        # 按换行符分割
        paragraphs = [p.strip() for p in content.split('\n') if p.strip()]
        
        # 如果段落太少，按句号分割
        if len(paragraphs) < 5:
            sentences = re.split(r'[。！？!?]', content)
            paragraphs = [s.strip() for s in sentences if s.strip()]
        
        return paragraphs
    
    def _extract_characters(self, content: str) -> List[str]:
        """提取角色名"""
        # 使用简单的启发式规则
        patterns = [
            r'[「"「]([^」"」]{2,4})[」"」]说道?',
            r'([\u4e00-\u9fa5]{2,4})[ ：:]',
            r'[称作叫名为](\w{2,4})[ ，。！]'
        ]
        
        characters = set()
        for pattern in patterns:
            matches = re.findall(pattern, content)
            for match in matches:
                if len(match) >= 2:  # 至少两个字
                    characters.add(match)
        
        return list(characters)[:20]  # 最多返回20个
    
    def _extract_character_names(self, content: str) -> List[str]:
        """提取角色名"""
        # 复用_extract_characters方法
        return self._extract_characters(content)
    
    def _extract_locations(self, content: str) -> List[str]:
        """提取地点"""
        # 常见地点关键词
        location_keywords = [
            '山', '河', '湖', '海', '城', '镇', '村', '庄',
            '殿', '宫', '阁', '楼', '院', '府', '门', '派',
            '森林', '沙漠', '草原', '岛屿', '大陆', '世界',
            '学校', '公司', '医院', '酒店', '餐厅', '商场'
        ]
        
        locations = set()
        for keyword in location_keywords:
            pattern = f'[\\u4e00-\\u9fa5]*{keyword}[\\u4e00-\\u9fa5]*'
            matches = re.findall(pattern, content)
            locations.update(matches)
        
        return list(locations)[:15]
    
    def _extract_time_periods(self, content: str) -> List[str]:
        """提取时间段"""
        time_patterns = [
            r'[今昨明前后来]天',
            r'[早中晚]上',
            r'[春夏秋冬]天?',
            r'[一二三四五六七八九十百千万]+年',
            r'[清晨|黎明|早晨|上午|中午|下午|傍晚|夜晚|深夜]'
        ]
        
        times = set()
        for pattern in time_patterns:
            matches = re.findall(pattern, content)
            times.update(matches)
        
        return list(times)
    
    def _analyze_emotional_arc(self, paragraphs: List[str]) -> List[Dict]:
        """分析情感弧线"""
        emotional_keywords = {
            'positive': ['高兴', '快乐', '喜悦', '兴奋', '幸福', '爱', '喜欢', '美好'],
            'negative': ['悲伤', '痛苦', '愤怒', '恐惧', '恨', '讨厌', '绝望', '死亡'],
            'neutral': ['说道', '想到', '看到', '听到', '走到', '开始', '结束']
        }
        
        emotional_scores = []
        for i, para in enumerate(paragraphs[:100]):  # 只分析前100段
            score = 0
            for word in emotional_keywords['positive']:
                if word in para:
                    score += 1
            for word in emotional_keywords['negative']:
                if word in para:
                    score -= 1
            
            emotional_scores.append({
                "paragraph_index": i,
                "score": score,
                "length": len(para)
            })
        
        return emotional_scores
    
    def _calculate_emotional_intensity(self, text: str) -> float:
        """计算情感强度"""
        # 简单的情感词典
        positive_words = ['高兴', '快乐', '开心', '兴奋', '幸福', '满足', '喜悦', '喜欢', '爱', '好', '棒', '优秀', '成功', '胜利', '希望', '光明', '温暖', '美好', '善良', '友好']
        negative_words = ['悲伤', '痛苦', '难过', '愤怒', '焦虑', '恐惧', '绝望', '讨厌', '恨', '坏', '差', '失败', '输', '失望', '黑暗', '寒冷', '丑陋', '邪恶', '敌对']
        
        # 计算情感词出现次数
        positive_count = sum(1 for word in positive_words if word in text)
        negative_count = sum(1 for word in negative_words if word in text)
        
        # 计算情感强度
        total_words = len(text)
        if total_words == 0:
            return 0.0
        
        intensity = (positive_count - negative_count) / total_words * 100
        return max(-1.0, min(1.0, intensity / 10))
    
    def _analyze_pacing(self, paragraphs: List[str]) -> Dict:
        """分析节奏"""
        if not paragraphs:
            return {}
        
        lengths = [len(p) for p in paragraphs]
        
        return {
            "avg_length": sum(lengths) / len(lengths),
            "max_length": max(lengths),
            "min_length": min(lengths),
            "variance": sum((l - sum(lengths)/len(lengths))**2 for l in lengths) / len(lengths),
            "fast_paced_paragraphs": sum(1 for l in lengths if l < 50),
            "slow_paced_paragraphs": sum(1 for l in lengths if l > 200)
        }
    
    def _extract_key_events(self, content: str) -> List[str]:
        """提取关键事件"""
        # 使用关键词提取
        event_keywords = ['突然', '竟然', '没想到', '原来', '终于', '开始', '结束', '决定', '发现']
        
        events = []
        sentences = re.split(r'[。！？!?]', content)
        
        for sentence in sentences:
            for keyword in event_keywords:
                if keyword in sentence and len(sentence) > 10:
                    events.append(sentence.strip())
                    break
        
        return events[:10]
    
    def _detect_genre(self, content: str) -> List[str]:
        """检测类型"""
        genre_patterns = {
            '仙侠': ['修仙', '修真', '法宝', '丹药', '秘境', '宗门'],
            '玄幻': ['魔法', '斗气', '武魂', '魂环', '斗罗', '神界'],
            '都市': ['公司', '总裁', '职场', '商业', '都市', '城市'],
            '科幻': ['科技', '宇宙', '星球', '外星', '未来', '智能'],
            '历史': ['古代', '皇帝', '将军', '战争', '历史', '朝代'],
            '言情': ['爱情', '恋爱', '感情', '结婚', '分手', '甜蜜']
        }
        
        genres = []
        for genre, keywords in genre_patterns.items():
            count = sum(1 for keyword in keywords if keyword in content)
            if count >= 2:  # 至少出现2个关键词
                genres.append({
                    "genre": genre,
                    "confidence": min(count / len(keywords), 1.0)
                })
        
        # 按置信度排序
        genres.sort(key=lambda x: x["confidence"], reverse=True)
        return genres
    
    def _split_into_scenes(self, content: str) -> List[str]:
        """分割为场景"""
        # 使用场景转换标记
        scene_dividers = [
            '\n\n',  # 空行
            '---', '===', '***',  # 分隔线
            '第[一二三四五六七八九十]+章',
            '第[0-9]+章',
            '[\\[（(][0-9]+[\\])）]',
            '时间：', '地点：', '场景：'
        ]
        
        # 尝试按分隔符分割
        for divider in scene_dividers:
            if re.search(divider, content):
                scenes = re.split(divider, content)
                scenes = [s.strip() for s in scenes if s.strip()]
                if len(scenes) > 1:
                    return scenes
        
        # 如果没有找到分隔符，按段落分割
        return self._split_paragraphs(content)
    
    def _score_scene_importance(self, scene: str, index: int, total_scenes: int) -> float:
        """评分场景重要性"""
        score = 0.0
        
        # 长度因素
        length_score = min(len(scene) / 100, 2.0)  # 最多2分
        score += length_score
        
        # 位置因素（开头和结尾更重要）
        position = index / total_scenes
        if position < 0.1 or position > 0.9:  # 开头10%或结尾10%
            score += 1.0
        elif 0.4 < position < 0.6:  # 中间部分
            score += 0.5
        
        # 情感强度因素
        emotional_keywords = ['高兴', '快乐', '悲伤', '痛苦', '愤怒', '恐惧']
        emotional_score = sum(1 for word in emotional_keywords if word in scene)
        score += min(emotional_score / 3, 1.0)
        
        # 关键事件因素
        event_keywords = ['突然', '竟然', '没想到', '原来', '终于']
        event_score = sum(1 for word in event_keywords if word in scene)
        score += min(event_score / 2, 1.0)
        
        # 对话密度
        dialogue_count = len(re.findall(r'[「"][^「」]{5,}?[」"]', scene))
        score += min(dialogue_count * 0.1, 1.0)
        
        # 情感词密度
        emotional_words = ['突然', '竟然', '震惊', '愤怒', '悲伤', '高兴', '爱', '恨']
        emotional_count = sum(1 for word in emotional_words if word in scene)
        score += min(emotional_count * 0.2, 1.0)
        
        return score
    
    def _count_character_mentions(self, scene: str) -> int:
        """统计角色提及次数"""
        # 简单统计：统计引号内的内容（对话）
        dialogues = re.findall(r'[「"]([^「」]{2,20})[」"]', scene)
        return len(dialogues)
    
    def _calculate_emotional_intensity(self, scene: str) -> float:
        """计算情感强度"""
        positive_words = ['高兴', '快乐', '喜悦', '兴奋', '幸福', '爱', '喜欢']
        negative_words = ['悲伤', '痛苦', '愤怒', '恐惧', '恨', '讨厌', '绝望']
        
        pos_count = sum(1 for word in positive_words if word in scene)
        neg_count = sum(1 for word in negative_words if word in scene)
        
        total = pos_count + neg_count
        if total == 0:
            return 0.0
        
        intensity = total / len(scene) * 100  # 每100字的情感词数量
        return min(intensity, 5.0)  # 最高5分
    
    def _extract_character_names(self, content: str) -> List[str]:
        """提取角色名（更精确）"""
        # 使用分词提取人名
        try:
            words = jieba.lcut(content)
            
            # 统计名词频率
            noun_counter = Counter()
            for word in words:
                if len(word) >= 2 and len(word) <= 4:  # 中文名通常2-4字
                    noun_counter[word] += 1
            
            # 返回最常见的名词
            return [name for name, _ in noun_counter.most_common(20)]
            
        except Exception:
            # 回退到简单方法
            return self._extract_characters(content)
    
    def _analyze_character(self, content: str, name: str) -> Optional[Dict]:
        """分析单个角色"""
        if not name or len(name) < 2:
            return None
        
        # 统计出现次数
        mention_count = content.count(name)
        
        if mention_count < 2:  # 出现太少，不分析
            return None
        
        # 提取包含该角色的句子
        pattern = f'[^。！？]*{name}[^。！？]*[。！？]'
        sentences = re.findall(pattern, content)
        
        # 分析角色特征
        gender = self._guess_character_gender(name, sentences)
        relationships = self._extract_relationships(name, content)
        
        return {
            "name": name,
            "mention_count": mention_count,
            "gender": gender,
            "sample_sentences": sentences[:5],  # 最多5句
            "relationships": relationships[:5],  # 最多5个关系
            "dialogues": self._extract_character_dialogues(name, content)[:3]  # 最多3句对话
        }
    
    def _guess_character_gender(self, name: str, sentences: List[str]) -> str:
        """猜测角色性别"""
        # 常见性别特征词
        male_indicators = ['他', '男', '兄', '弟', '哥', '爷', '父', '伯', '叔']
        female_indicators = ['她', '女', '姐', '妹', '姑', '姨', '母', '妈', '娘']
        
        text = ' '.join(sentences)
        
        male_count = sum(text.count(word) for word in male_indicators)
        female_count = sum(text.count(word) for word in female_indicators)
        
        if male_count > female_count * 1.5:
            return "男"
        elif female_count > male_count * 1.5:
            return "女"
        else:
            return "未知"
    
    def _extract_relationships(self, character_name: str, content: str) -> List[Dict]:
        """提取角色关系"""
        # 查找与角色同时出现的其他角色
        sentences = re.findall(f'[^。！？]*{character_name}[^。！？]*[。！？]', content)
        
        relationships = []
        for sentence in sentences:
            # 查找其他可能的角色名
            other_names = re.findall(r'[\u4e00-\u9fa5]{2,4}', sentence)
            for other in other_names:
                if other != character_name and len(other) >= 2:
                    # 检查关系类型
                    relation_type = self._determine_relationship(sentence, character_name, other)
                    
                    if relation_type:
                        relationships.append({
                            "character": other,
                            "relationship": relation_type,
                            "context": sentence[:100]
                        })
        
        return relationships[:10]
    
    def _determine_relationship(self, sentence: str, char1: str, char2: str) -> Optional[str]:
        """判断关系类型"""
        relationship_patterns = {
            '师徒': ['师父', '师傅', '徒弟', '弟子', '徒儿'],
            '父子': ['父亲', '爸爸', '儿子', '女儿', '母女', '母亲', '妈妈'],
            '兄弟': ['哥哥', '弟弟', '姐姐', '妹妹', '兄弟', '姐妹'],
            '夫妻': ['妻子', '丈夫', '老婆', '老公', '夫妇', '夫妻'],
            '朋友': ['朋友', '好友', '兄弟', '哥们', '姐妹'],
            '敌人': ['仇人', '敌人', '对手', '仇敌', '死对头'],
            '上下级': ['上司', '下属', '领导', '老板', '皇帝', '大臣']
        }
        
        for rel_type, keywords in relationship_patterns.items():
            for keyword in keywords:
                if keyword in sentence:
                    return rel_type
        
        return None
    
    def _extract_character_dialogues(self, character_name: str, content: str) -> List[str]:
        """提取角色对话"""
        # 查找角色说的话
        pattern = f'{character_name}[ ：:]*[「"]([^「」]{5,50}?)[」"]'
        dialogues = re.findall(pattern, content)
        return dialogues[:5]
    
    def _split_into_four_parts(self, content: str) -> List[str]:
        """将内容分为四部分"""
        length = len(content)
        part_length = length // 4
        
        return [
            content[:part_length],
            content[part_length:part_length*2],
            content[part_length*2:part_length*3],
            content[part_length*3:]
        ]
    
    def _analyze_story_part(self, part: str, part_name: str) -> Dict:
        """分析故事部分"""
        return {
            "part_name": part_name,
            "length": len(part),
            "paragraph_count": len(self._split_paragraphs(part)),
            "key_events": self._extract_key_events(part),
            "characters_introduced": self._extract_characters(part),
            "emotional_tone": self._analyze_emotional_tone(part)
        }
    
    def _analyze_emotional_tone(self, text: str) -> str:
        """分析情感基调"""
        positive_words = ['高兴', '快乐', '希望', '成功', '胜利', '爱']
        negative_words = ['悲伤', '失败', '死亡', '痛苦', '绝望', '恨']
        
        pos_count = sum(text.count(word) for word in positive_words)
        neg_count = sum(text.count(word) for word in negative_words)
        
        if pos_count > neg_count * 2:
            return "积极"
        elif neg_count > pos_count * 2:
            return "消极"
        else:
            return "中性"
    
    def _generate_pacing_notes(self, parts: List[str]) -> List[str]:
        """生成节奏说明"""
        notes = []
        part_names = ["开端", "发展", "高潮", "结局"]
        
        for i, (part, name) in enumerate(zip(parts, part_names)):
            length = len(part)
            
            if length < 100:
                notes.append(f"{name}部分较短，可能需要扩展")
            elif length > 1000:
                notes.append(f"{name}部分较长，考虑精简")
            
            # 检查对话密度
            dialogues = re.findall(r'[「"]([^「」]{5,}?)[」"]', part)
            dialogue_ratio = len(''.join(dialogues)) / max(length, 1)
            
            if dialogue_ratio > 0.3:
                notes.append(f"{name}部分对话较多，节奏较慢")
            elif dialogue_ratio < 0.1:
                notes.append(f"{name}部分叙述较多，节奏较快")
        
        return notes
    
    def analyze_story(self, novel_content: str) -> Dict[str, Any]:
        """
        分析小说内容（兼容旧接口）
        
        Args:
            novel_content: 小说内容
            
        Returns:
            分析结果
        """
        logger.info("分析小说内容")
        
        # 使用新的分析方法
        structure_analysis = self.analyze_structure(novel_content)
        
        # 提取关键场景
        key_scenes = self.extract_key_scenes(novel_content, count=5)
        
        # 提取角色
        characters = self.analyze_characters(novel_content)
        
        # 生成故事节奏表
        beat_sheet = self.generate_story_beat_sheet(novel_content)
        
        # 计算情感基调
        emotional_arc = structure_analysis.get('emotional_arc', [])
        if emotional_arc:
            # 使用新的score字段
            emotion_score = emotional_arc[0].get('score', 0)
            emotion = '积极' if emotion_score > 0 else '消极'
        else:
            emotion = '消极'
        
        return {
            'title': structure_analysis.get('title', '未知标题'),
            'characters': characters,
            'scenes': [scene['content'] for scene in key_scenes],
            'plot': structure_analysis.get('key_events', []),
            'emotion': emotion
        }
