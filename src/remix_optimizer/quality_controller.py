from typing import Dict, List, Tuple, Optional, Any
from dataclasses import dataclass
import re

class QualityController:
    def __init__(self):
        self._quality_criteria = {
            'text': {
                'length': {'weight': 0.3, 'min': 50, 'max': 1000},
                'grammar': {'weight': 0.3, 'pattern': r'[，。！？；："\'（）]'},
                'coherence': {'weight': 0.2, 'keywords': ['因此', '所以', '但是', '然而', '此外']},
                'vocabulary': {'weight': 0.2, 'min_unique_words': 20}
            },
            'image': {
                'resolution': {'weight': 0.4, 'min_width': 800, 'min_height': 600},
                'clarity': {'weight': 0.3, 'criteria': ['清晰', '锐利', '无噪点']},
                'composition': {'weight': 0.2, 'criteria': ['平衡', '层次感', '主题突出']},
                'color': {'weight': 0.1, 'criteria': ['协调', '鲜艳', '自然']}
            },
            'audio': {
                'quality': {'weight': 0.4, 'criteria': ['清晰', '无噪音', '无失真']},
                'length': {'weight': 0.2, 'min': 1, 'max': 600},
                'volume': {'weight': 0.2, 'min': 0.3, 'max': 0.8},
                'clarity': {'weight': 0.2, 'criteria': ['语音清晰', '背景音乐适中']}
            }
        }
    
    def evaluate_quality(self, content: str, content_type: str = 'text') -> Dict[str, Any]:
        
        if content_type not in self._quality_criteria:
            return {
                'status': 'error',
                'message': f'不支持的内容类型: {content_type}'
            }
        
        if content_type == 'text':
            scores = self._evaluate_text_quality(content)
        elif content_type == 'image':
            scores = self._evaluate_image_quality(content)
        elif content_type == 'audio':
            scores = self._evaluate_audio_quality(content)
        else:
            scores = {}
        
        total_score = self._calculate_total_score(scores, content_type)
        quality_level = self._determine_quality_level(total_score)
        
        return {
            'quality_score': total_score,
            'quality_level': quality_level,
            'detailed_scores': scores,
            'suggestions': self._generate_improvement_suggestions(scores, content_type)
        }
    
    def _evaluate_text_quality(self, text: str) -> Dict[str, float]:
        
        scores = {}
        criteria = self._quality_criteria['text']
        
        length = len(text)
        length_score = min(100, max(0, (length - criteria['length']['min']) / (criteria['length']['max'] - criteria['length']['min']) * 100))
        scores['length'] = length_score
        
        grammar_score = self._evaluate_grammar(text, criteria['grammar']['pattern'])
        scores['grammar'] = grammar_score
        
        coherence_score = self._evaluate_coherence(text, criteria['coherence']['keywords'])
        scores['coherence'] = coherence_score
        
        vocabulary_score = self._evaluate_vocabulary(text, criteria['vocabulary']['min_unique_words'])
        scores['vocabulary'] = vocabulary_score
        
        return scores
    
    def _evaluate_image_quality(self, image_path: str) -> Dict[str, float]:
        
        scores = {
            'resolution': 80.0,
            'clarity': 75.0,
            'composition': 85.0,
            'color': 80.0
        }
        
        return scores
    
    def _evaluate_audio_quality(self, audio_path: str) -> Dict[str, float]:
        
        scores = {
            'quality': 85.0,
            'length': 90.0,
            'volume': 80.0,
            'clarity': 85.0
        }
        
        return scores
    
    def _evaluate_grammar(self, text: str, pattern: str) -> float:
        
        punctuation_count = len(re.findall(pattern, text))
        sentence_count = len(re.split(r'[。！？.!?]', text)) - 1
        
        if sentence_count == 0:
            return 0.0
        
        punctuation_per_sentence = punctuation_count / sentence_count
        score = min(100, max(0, punctuation_per_sentence * 20))
        
        return score
    
    def _evaluate_coherence(self, text: str, keywords: List[str]) -> float:
        
        keyword_count = sum(1 for keyword in keywords if keyword in text)
        score = min(100, keyword_count / len(keywords) * 100)
        
        return score
    
    def _evaluate_vocabulary(self, text: str, min_unique_words: int) -> float:
        
        words = text.split()
        unique_words = set(words)
        unique_word_count = len(unique_words)
        
        score = min(100, max(0, (unique_word_count - min_unique_words) / min_unique_words * 100))
        
        return score
    
    def _calculate_total_score(self, scores: Dict[str, float], content_type: str) -> int:
        
        total_score = 0
        criteria = self._quality_criteria[content_type]
        
        for criterion, weight_info in criteria.items():
            if criterion in scores:
                total_score += scores[criterion] * weight_info['weight']
        
        return int(total_score)
    
    def _determine_quality_level(self, score: int) -> str:
        
        if score >= 90:
            return '高'
        elif score >= 70:
            return '中'
        elif score >= 50:
            return '低'
        else:
            return '极差'
    
    def _generate_improvement_suggestions(self, scores: Dict[str, float], content_type: str) -> List[str]:
        
        suggestions = []
        
        if content_type == 'text':
            if scores.get('length', 0) < 60:
                suggestions.append('增加文本长度，提供更详细的内容')
            if scores.get('grammar', 0) < 60:
                suggestions.append('改进语法和标点使用')
            if scores.get('coherence', 0) < 60:
                suggestions.append('增加连接词，提高文本连贯性')
            if scores.get('vocabulary', 0) < 60:
                suggestions.append('使用更丰富的词汇')
        
        elif content_type == 'image':
            suggestions.append('确保图片分辨率足够高')
            suggestions.append('提高图片清晰度和构图')
        
        elif content_type == 'audio':
            suggestions.append('确保音频质量清晰，无噪音')
            suggestions.append('调整音量至合适水平')
        
        if not suggestions:
            suggestions.append('内容质量良好，无需改进')
        
        return suggestions
    
    def batch_evaluate_quality(self, content_list: List[str], content_type: str = 'text') -> List[Dict[str, Any]]:
        
        results = []
        for content in content_list:
            result = self.evaluate_quality(content, content_type)
            results.append(result)
        
        return results
    
    def compare_quality(self, quality_results: List[Dict[str, Any]]) -> Dict[str, Any]:
        
        if not quality_results:
            return {}
        
        scores = [result['quality_score'] for result in quality_results]
        average_score = sum(scores) / len(scores)
        highest_score = max(scores)
        lowest_score = min(scores)
        
        return {
            'average_score': average_score,
            'highest_score': highest_score,
            'lowest_score': lowest_score,
            'quality_distribution': {
                '高': sum(1 for r in quality_results if r['quality_level'] == '高'),
                '中': sum(1 for r in quality_results if r['quality_level'] == '中'),
                '低': sum(1 for r in quality_results if r['quality_level'] == '低'),
                '极差': sum(1 for r in quality_results if r['quality_level'] == '极差')
            }
        }

if __name__ == "__main__":
    controller = QualityController()
    
    test_text = "这是一段测试文本，用于评估质量。文本长度适中，包含适当的标点符号。因此，文本的连贯性较好。"
    result = controller.evaluate_quality(test_text)
    print("质量评估结果:", result)