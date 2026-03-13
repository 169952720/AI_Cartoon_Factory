
"""
遗传算法引擎
实现特征继承、混合特征生成、特征突变、血统追踪等功能
"""

import random
import logging
from dataclasses import dataclass, field
from enum import Enum
from datetime import datetime
import uuid

from .character_template import (
    CharacterTemplate, Gender, AgeGroup, 
    PersonalityTrait, CharacterAppearance, CharacterVoice
)

logger = logging.getLogger(__name__)


class MutationType(Enum):
    """突变类型"""
    RANDOM = "random"
    APPEARANCE = "appearance"
    PERSONALITY = "personality"
    VOICE = "voice"
    BACKGROUND = "background"


class InheritanceStrategy(Enum):
    """继承策略"""
    DOMINANT = "dominant"
    RECESSIVE = "recessive"
    BLEND = "blend"
    RANDOM = "random"


@dataclass
class FeatureWeight:
    """特征权重"""
    feature_name: str
    weight: float
    inheritable: bool = True


@dataclass
class GenealogyRecord:
    """血统记录"""
    record_id: str
    child_template_id: str
    parent_template_ids: list
    generation: int
    inheritance_method: str
    mutation_rate: float
    mutations: list = field(default_factory=list)
    created_at: str = field(default_factory=lambda: datetime.now().isoformat())


@dataclass
class Chromosome:
    """染色体（特征集合）"""
    chromosome_id: str
    template_id: str
    features: dict
    fitness: float = 0.0


class GeneticEngine:
    """遗传算法引擎"""
    
    def __init__(self):
        """初始化遗传引擎"""
        self._genealogy = {}
        self._default_weights = self._init_default_weights()
    
    def _init_default_weights(self):
        """初始化默认特征权重"""
        return [
            FeatureWeight('hair_color', 0.8),
            FeatureWeight('hair_style', 0.7),
            FeatureWeight('eye_color', 0.9),
            FeatureWeight('skin_tone', 0.85),
            FeatureWeight('height', 0.6),
            FeatureWeight('body_type', 0.5),
            FeatureWeight('clothing_style', 0.4),
            FeatureWeight('pitch', 0.5),
            FeatureWeight('speed', 0.5),
            FeatureWeight('tone', 0.6),
            FeatureWeight('accent', 0.3),
        ]
    
    def create_hybrid_template(self, parent_templates,
                               strategy=InheritanceStrategy.BLEND,
                               mutation_rate=0.1,
                               custom_weights=None):
        """
        创建混合特征模板
        
        Args:
            parent_templates: 父模板列表（1-2个）
            strategy: 继承策略
            mutation_rate: 突变率
            custom_weights: 自定义特征权重
            
        Returns:
            新的混合模板
        """
        if not parent_templates:
            raise ValueError("至少需要一个父模板")
        
        if len(parent_templates) > 2:
            logger.warning("遗传算法通常只支持1-2个父模板，将使用前2个")
            parent_templates = parent_templates[:2]
        
        weights = custom_weights or self._default_weights
        weight_dict = {w.feature_name: w.weight for w in weights}
        
        # 创建新模板
        new_template = self._inherit_features(parent_templates, strategy, weight_dict)
        new_template.template_id = str(uuid.uuid4())[:8]
        
        # 应用突变
        mutations = []
        if random.random() < mutation_rate:
            new_template, mutations = self._apply_mutation(new_template, mutation_rate)
        
        # 记录血统
        self._record_genealogy(
            new_template.template_id,
            [p.template_id for p in parent_templates],
            len(parent_templates),
            strategy.value,
            mutation_rate,
            mutations
        )
        
        return new_template
    
    def _inherit_features(self, parents, strategy, weights):
        """继承特征"""
        if len(parents) == 1:
            # 单亲继承
            parent = parents[0]
            return CharacterTemplate(
                template_id=parent.template_id,
                name=f"{parent.name} (克隆)",
                gender=parent.gender,
                age_group=parent.age_group,
                appearance=CharacterAppearance(**parent.appearance.__dict__),
                personality_traits=parent.personality_traits.copy(),
                background_story=parent.background_story,
                voice=CharacterVoice(**parent.voice.__dict__) if parent.voice else None,
                tags=parent.tags.copy(),
                parent_template_id=parent.template_id
            )
        
        # 双亲继承
        parent1, parent2 = parents
        
        # 混合外观
        new_appearance = CharacterAppearance()
        
        if strategy == InheritanceStrategy.DOMINANT:
            # 显性继承 - 随机选择一个父本的特征
            new_appearance.hair_color = random.choice([p.appearance.hair_color for p in parents])
            new_appearance.hair_style = random.choice([p.appearance.hair_style for p in parents])
            new_appearance.eye_color = random.choice([p.appearance.eye_color for p in parents])
            new_appearance.skin_tone = random.choice([p.appearance.skin_tone for p in parents])
            new_appearance.height = random.choice([p.appearance.height for p in parents])
            new_appearance.body_type = random.choice([p.appearance.body_type for p in parents])
            new_appearance.clothing_style = random.choice([p.appearance.clothing_style for p in parents])
        elif strategy == InheritanceStrategy.BLEND:
            # 混合继承 - 权重混合
            new_appearance.hair_color = self._blend_color(
                parent1.appearance.hair_color, 
                parent2.appearance.hair_color,
                weights.get('hair_color', 0.5)
            )
            new_appearance.hair_style = random.choice([p.appearance.hair_style for p in parents])
            new_appearance.eye_color = self._blend_color(
                parent1.appearance.eye_color, 
                parent2.appearance.eye_color,
                weights.get('eye_color', 0.5)
            )
            new_appearance.skin_tone = self._blend_color(
                parent1.appearance.skin_tone, 
                parent2.appearance.skin_tone,
                weights.get('skin_tone', 0.5)
            )
            if parent1.appearance.height and parent2.appearance.height:
                new_appearance.height = int((parent1.appearance.height + parent2.appearance.height) / 2)
            new_appearance.body_type = random.choice([p.appearance.body_type for p in parents])
            new_appearance.clothing_style = random.choice([p.appearance.clothing_style for p in parents])
        else:
            # 随机继承
            new_appearance.hair_color = random.choice([p.appearance.hair_color for p in parents])
            new_appearance.hair_style = random.choice([p.appearance.hair_style for p in parents])
            new_appearance.eye_color = random.choice([p.appearance.eye_color for p in parents])
            new_appearance.skin_tone = random.choice([p.appearance.skin_tone for p in parents])
            new_appearance.height = random.choice([p.appearance.height for p in parents])
            new_appearance.body_type = random.choice([p.appearance.body_type for p in parents])
            new_appearance.clothing_style = random.choice([p.appearance.clothing_style for p in parents])
        
        # 混合性格特征
        all_traits = set()
        for parent in parents:
            all_traits.update(parent.personality_traits)
        new_personality_traits = random.sample(list(all_traits), min(3, len(all_traits)))
        
        # 混合声音
        new_voice = None
        if parent1.voice or parent2.voice:
            voice1 = parent1.voice or CharacterVoice()
            voice2 = parent2.voice or CharacterVoice()
            new_voice = CharacterVoice(
                pitch=self._blend_float(voice1.pitch, voice2.pitch, 0.5),
                speed=self._blend_float(voice1.speed, voice2.speed, 0.5),
                tone=random.choice([voice1.tone, voice2.tone]),
                accent=random.choice([voice1.accent, voice2.accent])
            )
        
        # 混合标签
        all_tags = set()
        for parent in parents:
            all_tags.update(parent.tags)
        new_tags = list(all_tags)
        
        # 选择性别和年龄组
        new_gender = random.choice([p.gender for p in parents])
        new_age_group = random.choice([p.age_group for p in parents])
        
        return CharacterTemplate(
            template_id="",
            name=f"混合角色_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
            gender=new_gender,
            age_group=new_age_group,
            appearance=new_appearance,
            personality_traits=new_personality_traits,
            background_story=f"由 {parent1.name} 和 {parent2.name} 混合生成",
            voice=new_voice,
            tags=new_tags,
            parent_template_id=f"{parent1.template_id},{parent2.template_id}"
        )
    
    def _blend_color(self, color1, color2, weight):
        """混合颜色（简化版本）"""
        if not color1 and not color2:
            return None
        if not color1:
            return color2
        if not color2:
            return color1
        return color1 if random.random() < weight else color2
    
    def _blend_float(self, val1, val2, weight):
        """混合浮点值"""
        if val1 is None and val2 is None:
            return None
        if val1 is None:
            return val2
        if val2 is None:
            return val1
        return val1 * weight + val2 * (1 - weight)
    
    def _apply_mutation(self, template, mutation_rate):
        """应用突变"""
        mutations = []
        mutation_type = random.choice(list(MutationType))
        
        if mutation_type == MutationType.APPEARANCE or mutation_type == MutationType.RANDOM:
            # 突变外观
            feature = random.choice(['hair_color', 'hair_style', 'eye_color', 'skin_tone'])
            if feature == 'hair_color':
                template.appearance.hair_color = self._random_color()
            elif feature == 'hair_style':
                template.appearance.hair_style = random.choice(['short', 'long', 'curly', 'spiky', 'wavy'])
            elif feature == 'eye_color':
                template.appearance.eye_color = self._random_color()
            elif feature == 'skin_tone':
                template.appearance.skin_tone = self._random_color()
            mutations.append(f"appearance_{feature}")
        
        if mutation_type == MutationType.PERSONALITY or mutation_type == MutationType.RANDOM:
            # 突变为格
            all_traits = list(PersonalityTrait)
            new_trait = random.choice(all_traits)
            if new_trait not in template.personality_traits:
                if template.personality_traits:
                    template.personality_traits.pop()
                template.personality_traits.append(new_trait)
                mutations.append(f"personality_{new_trait.value}")
        
        if mutation_type == MutationType.VOICE or mutation_type == MutationType.RANDOM:
            # 突变声音
            if template.voice:
                template.voice.pitch = random.uniform(0.5, 1.5)
                mutations.append("voice_pitch")
        
        if mutation_type == MutationType.BACKGROUND or mutation_type == MutationType.RANDOM:
            # 突变背景
            if template.background_story:
                template.background_story += " [突变]"
                mutations.append("background")
        
        return template, mutations
    
    def _random_color(self):
        """随机颜色"""
        colors = ['#FF0000', '#00FF00', '#0000FF', '#FFFF00', '#FF00FF', 
                 '#00FFFF', '#800000', '#008000', '#000080', '#808000']
        return random.choice(colors)
    
    def _record_genealogy(self, child_id, parent_ids,
                        generation, method, mutation_rate,
                        mutations):
        """记录血统"""
        record = GenealogyRecord(
            record_id=str(uuid.uuid4())[:8],
            child_template_id=child_id,
            parent_template_ids=parent_ids,
            generation=generation,
            inheritance_method=method,
            mutation_rate=mutation_rate,
            mutations=mutations
        )
        
        if child_id not in self._genealogy:
            self._genealogy[child_id] = []
        self._genealogy[child_id].append(record)
        
        logger.info(f"记录血统: {child_id} 来自 {parent_ids}, 第{generation}代")
    
    def get_genealogy(self, template_id):
        """获取血统记录"""
        return self._genealogy.get(template_id, [])
    
    def evolve_population(self, templates,
                        population_size=10,
                        generations=5,
                        mutation_rate=0.2):
        """
        进化种群
        
        Args:
            templates: 初始模板
            population_size: 种群大小
            generations: 进化代数
            mutation_rate: 突变率
            
        Returns:
            进化后的模板种群
        """
        population = templates.copy()
        
        for gen in range(generations):
            logger.info(f"进化第 {gen + 1} 代...")
            
            new_population = []
            
            # 选择适应度高的模板
            selected = self._selection(population, population_size // 2)
            
            # 交叉
            for i in range(0, len(selected), 2):
                if i + 1 < len(selected):
                    parent1 = selected[i]
                    parent2 = selected[i + 1]
                    child = self.create_hybrid_template(
                        [parent1, parent2],
                        mutation_rate=mutation_rate
                    )
                    new_population.append(child)
            
            # 保持种群大小
            while len(new_population) < population_size:
                new_population.append(random.choice(population))
            
            population = new_population
        
        logger.info(f"进化完成，最终种群大小: {len(population)}")
        return population
    
    def _selection(self, population, count):
        """选择适应度高的模板（简化版）"""
        # 简化的选择：随机选择
        return random.sample(population, min(count, len(population)))
    
    def calculate_fitness(self, template):
        """计算适应度（简化版）"""
        # 简化的适应度计算
        fitness = 0.5
        if len(template.personality_traits) >= 2:
            fitness += 0.1
        if template.appearance.hair_color and template.appearance.eye_color:
            fitness += 0.1
        if len(template.tags) >= 3:
            fitness += 0.1
        return fitness

