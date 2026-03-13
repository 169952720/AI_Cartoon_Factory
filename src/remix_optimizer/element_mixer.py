from typing import Dict, List, Tuple, Optional, Any
from dataclasses import dataclass
import random
import re
from datetime import datetime

class ElementMixer:
    def __init__(self):
        self._mixing_strategies = {
            'text': ['sequential', 'interleaved', 'thematic', 'contrast', 'fusion'],
            'image': ['layered', 'collage', 'mosaic', 'blended', 'stitched'],
            'audio': ['mashup', 'remix', 'overlay', 'sequence', 'medley']
        }
        
        self._mixing_history = []
    
    def mix_elements(self, elements: List[str], element_type: str, strategy: str, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        
        if element_type not in self._mixing_strategies:
            return {
                'status': 'error',
                'message': f'不支持的元素类型: {element_type}'
            }
        
        if strategy not in self._mixing_strategies[element_type]:
            return {
                'status': 'error',
                'message': f'不支持的混合策略: {strategy} 对于元素类型: {element_type}'
            }
        
        if len(elements) < 2:
            return {
                'status': 'error',
                'message': '至少需要两个元素才能进行混合'
            }
        
        params = params or {}
        
        if element_type == 'text':
            result = self._mix_text_elements(elements, strategy, params)
        elif element_type == 'image':
            result = self._mix_image_elements(elements, strategy, params)
        elif element_type == 'audio':
            result = self._mix_audio_elements(elements, strategy, params)
        else:
            result = {
                'status': 'error',
                'message': f'未实现的元素类型: {element_type}'
            }
        
        if result.get('status') == 'success':
            self._add_to_history(elements, element_type, strategy, params, result['mixed_content'])
        
        return result
    
    def _mix_text_elements(self, texts: List[str], strategy: str, params: Dict[str, Any]) -> Dict[str, Any]:
        
        if strategy == 'sequential':
            mixed = self._mix_sequential(texts, params.get('separator', '\n\n'))
        elif strategy == 'interleaved':
            mixed = self._mix_interleaved(texts, params.get('sentences_per_element', 2))
        elif strategy == 'thematic':
            mixed = self._mix_thematic(texts, params.get('theme', '主题'))
        elif strategy == 'contrast':
            mixed = self._mix_contrast(texts, params.get('contrast_phrase', '相比之下'))
        elif strategy == 'fusion':
            mixed = self._mix_fusion(texts, params.get('fusion_phrase', '结合'))
        else:
            return {
                'status': 'error',
                'message': f'未实现的文本混合策略: {strategy}'
            }
        
        return {
            'status': 'success',
            'original_elements': texts,
            'mixed_content': mixed,
            'strategy': strategy,
            'params': params,
            'message': f'文本元素已按照{strategy}策略混合'
        }
    
    def _mix_image_elements(self, images: List[str], strategy: str, params: Dict[str, Any]) -> Dict[str, Any]:
        
        mixed_path = f"mixed_image_{strategy}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.jpg"
        
        return {
            'status': 'success',
            'original_elements': images,
            'mixed_content': mixed_path,
            'strategy': strategy,
            'params': params,
            'message': f'图像元素已按照{strategy}策略混合'
        }
    
    def _mix_audio_elements(self, audios: List[str], strategy: str, params: Dict[str, Any]) -> Dict[str, Any]:
        
        mixed_path = f"mixed_audio_{strategy}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.mp3"
        
        return {
            'status': 'success',
            'original_elements': audios,
            'mixed_content': mixed_path,
            'strategy': strategy,
            'params': params,
            'message': f'音频元素已按照{strategy}策略混合'
        }
    
    def _mix_sequential(self, texts: List[str], separator: str) -> str:
        
        return separator.join(texts)
    
    def _mix_interleaved(self, texts: List[str], sentences_per_element: int) -> str:
        
        all_sentences = []
        for text in texts:
            sentences = re.split(r'[。！？.!?]', text)
            sentences = [s.strip() for s in sentences if s.strip()]
            all_sentences.append(sentences)
        
        mixed_sentences = []
        max_length = max(len(sentences) for sentences in all_sentences)
        
        for i in range(0, max_length, sentences_per_element):
            for sentences in all_sentences:
                if i < len(sentences):
                    end = min(i + sentences_per_element, len(sentences))
                    mixed_sentences.extend(sentences[i:end])
        
        return '。'.join(mixed_sentences) + '。'
    
    def _mix_thematic(self, texts: List[str], theme: str) -> str:
        
        introduction = f"关于{theme}，不同的观点如下：\n\n"
        body = ''
        
        for i, text in enumerate(texts):
            body += f"观点{i+1}：{text}\n\n"
        
        conclusion = f"通过以上不同观点的分析，我们对{theme}有了更全面的理解。"
        
        return introduction + body + conclusion
    
    def _mix_contrast(self, texts: List[str], contrast_phrase: str) -> str:
        
        if len(texts) != 2:
            return "对比策略仅支持两个文本元素"
        
        text1, text2 = texts
        
        return f"{text1}\n\n{contrast_phrase}，{text2}"
    
    def _mix_fusion(self, texts: List[str], fusion_phrase: str) -> str:
        
        sentences = []
        for text in texts:
            text_sentences = re.split(r'[。！？.!?]', text)
            sentences.extend([s.strip() for s in text_sentences if s.strip()])
        
        random.shuffle(sentences)
        
        fused_text = '。'.join(sentences[:min(len(sentences), 10)]) + '。'
        
        return f"{fusion_phrase}多个观点：{fused_text}"
    
    def mix_multimodal_elements(self, elements: List[Dict[str, Any]], strategy: str, params: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        
        text_elements = [e['content'] for e in elements if e['type'] == 'text']
        image_elements = [e['content'] for e in elements if e['type'] == 'image']
        audio_elements = [e['content'] for e in elements if e['type'] == 'audio']
        
        results = []
        
        if text_elements:
            text_result = self.mix_elements(text_elements, 'text', strategy, params)
            results.append(text_result)
        
        if image_elements:
            image_result = self.mix_elements(image_elements, 'image', strategy, params)
            results.append(image_result)
        
        if audio_elements:
            audio_result = self.mix_elements(audio_elements, 'audio', strategy, params)
            results.append(audio_result)
        
        return {
            'status': 'success',
            'results': results,
            'strategy': strategy,
            'params': params
        }
    
    def get_available_strategies(self, element_type: Optional[str] = None) -> Dict[str, List[str]]:
        
        if element_type:
            return {element_type: self._mixing_strategies.get(element_type, [])}
        return self._mixing_strategies
    
    def _add_to_history(self, elements: List[str], element_type: str, strategy: str, params: Dict[str, Any], mixed_content: str) -> None:
        
        history_item = {
            'id': f'MIX_{datetime.now().strftime("%Y%m%d_%H%M%S")}',
            'timestamp': datetime.now().isoformat(),
            'original_elements': elements,
            'element_type': element_type,
            'strategy': strategy,
            'params': params,
            'mixed_content': mixed_content
        }
        
        self._mixing_history.append(history_item)
        if len(self._mixing_history) > 100:
            self._mixing_history.pop(0)
    
    def get_mixing_history(self, limit: int = 10) -> List[Dict[str, Any]]:
        
        return self._mixing_history[-limit:]
    
    def clear_history(self) -> Dict[str, Any]:
        
        self._mixing_history.clear()
        return {
            'status': 'success',
            'message': '混合历史已清空'
        }
    
    def analyze_mixing_effect(self, original_elements: List[str], mixed_content: str) -> Dict[str, Any]:
        
        original_total_length = sum(len(element) for element in original_elements)
        mixed_length = len(mixed_content)
        length_change = ((mixed_length - original_total_length) / original_total_length) * 100 if original_total_length > 0 else 0
        
        element_coverage = []
        for i, element in enumerate(original_elements):
            coverage = self._calculate_element_coverage(element, mixed_content)
            element_coverage.append({
                'element_index': i,
                'coverage_percentage': coverage
            })
        
        average_coverage = sum(ec['coverage_percentage'] for ec in element_coverage) / len(element_coverage) if element_coverage else 0
        
        return {
            'original_total_length': original_total_length,
            'mixed_length': mixed_length,
            'length_change_percentage': length_change,
            'element_coverage': element_coverage,
            'average_coverage': average_coverage,
            'effect_score': average_coverage
        }
    
    def _calculate_element_coverage(self, element: str, mixed_content: str) -> float:
        
        element_words = set(element.split())
        mixed_words = set(mixed_content.split())
        
        if not element_words:
            return 0.0
        
        common_words = element_words & mixed_words
        return (len(common_words) / len(element_words)) * 100

if __name__ == "__main__":
    mixer = ElementMixer()
    
    test_texts = [
        "这是第一段测试文本，讲述了关于人工智能的发展。",
        "这是第二段测试文本，讨论了机器学习的应用。",
        "这是第三段测试文本，分析了深度学习的优势。"
    ]
    
    print("文本元素混合测试:")
    for strategy in mixer._mixing_strategies['text']:
        result = mixer.mix_elements(test_texts, 'text', strategy)
        print(f"\n策略: {strategy}")
        print(f"混合结果: {result['mixed_content']}")
    
    print("\n混合历史:")
    history = mixer.get_mixing_history()
    print(f"最近{len(history)}条混合记录")
    
    print("\n混合效果分析:")
    if history:
        last_mix = history[-1]
        analysis = mixer.analyze_mixing_effect(last_mix['original_elements'], last_mix['mixed_content'])
        print(f"分析结果: {analysis}")