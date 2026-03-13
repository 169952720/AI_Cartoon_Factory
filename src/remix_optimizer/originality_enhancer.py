import re
import random
from typing import Dict, List, Tuple, Optional, Any
from dataclasses import dataclass
import nltk
from nltk.corpus import stopwords
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np

class OriginalityEnhancer:
    def __init__(self):
        self._stop_words = set(stopwords.words('chinese'))
        self._vectorizer = TfidfVectorizer(stop_words=list(self._stop_words))
        
    def analyze_originality(self, content: str, reference_content: str) -> Dict[str, Any]:
        
        similarity = self._calculate_similarity(content, reference_content)
        originality_score = max(0, 100 - (similarity * 100))
        
        issues = self._identify_similarity_issues(content, reference_content)
        
        return {
            'originality_score': originality_score,
            'similarity_percentage': similarity * 100,
            'issues': issues,
            'suggestions': self._generate_enhancement_suggestions(issues, originality_score)
        }
    
    def enhance_originality(self, content: str, reference_content: str, enhancement_level: str = 'medium') -> Dict[str, Any]:
        
        enhancement_methods = {
            'low': self._enhance_low,
            'medium': self._enhance_medium,
            'high': self._enhance_high
        }
        
        enhanced_content = enhancement_methods.get(enhancement_level, self._enhance_medium)(content, reference_content)
        
        enhanced_analysis = self.analyze_originality(enhanced_content, reference_content)
        
        return {
            'original_content': content,
            'enhanced_content': enhanced_content,
            'originality_improvement': enhanced_analysis['originality_score'] - self.analyze_originality(content, reference_content)['originality_score'],
            'analysis': enhanced_analysis
        }
    
    def _calculate_similarity(self, text1: str, text2: str) -> float:
        
        if not text1 or not text2:
            return 0.0
        
        try:
            vectors = self._vectorizer.fit_transform([text1, text2])
            similarity = cosine_similarity(vectors[0], vectors[1])[0][0]
            return float(similarity)
        except:
            return 0.0
    
    def _identify_similarity_issues(self, content: str, reference_content: str) -> List[str]:
        
        issues = []
        
        content_sentences = self._split_into_sentences(content)
        reference_sentences = self._split_into_sentences(reference_content)
        
        for sentence in content_sentences:
            for ref_sentence in reference_sentences:
                if len(sentence) > 10 and self._calculate_similarity(sentence, ref_sentence) > 0.8:
                    issues.append(f"高度相似的句子: {sentence[:50]}...")
                    break
        
        content_phrases = self._extract_key_phrases(content)
        reference_phrases = self._extract_key_phrases(reference_content)
        
        common_phrases = set(content_phrases) & set(reference_phrases)
        if common_phrases:
            issues.append(f"共用关键短语: {', '.join(list(common_phrases)[:3])}...")
        
        return issues
    
    def _generate_enhancement_suggestions(self, issues: List[str], originality_score: float) -> List[str]:
        
        suggestions = []
        
        if originality_score < 30:
            suggestions.append("完全重写内容，改变叙述角度和结构")
            suggestions.append("引入新的角色、情节或观点")
            suggestions.append("使用不同的表达方式和修辞手法")
        elif originality_score < 60:
            suggestions.append("修改相似度过高的句子和段落")
            suggestions.append("增加原创内容和个人见解")
            suggestions.append("调整内容结构和叙述顺序")
        else:
            suggestions.append("微调表达方式，保持原创性")
            suggestions.append("增加独特的细节和例子")
        
        if issues:
            suggestions.append("针对识别出的相似部分进行重点修改")
        
        return suggestions
    
    def _enhance_low(self, content: str, reference_content: str) -> str:
        
        sentences = self._split_into_sentences(content)
        enhanced_sentences = []
        
        for sentence in sentences:
            if self._calculate_similarity(sentence, reference_content) > 0.7:
                enhanced_sentence = self._paraphrase_sentence(sentence)
                enhanced_sentences.append(enhanced_sentence)
            else:
                enhanced_sentences.append(sentence)
        
        return ' '.join(enhanced_sentences)
    
    def _enhance_medium(self, content: str, reference_content: str) -> str:
        
        paragraphs = self._split_into_paragraphs(content)
        enhanced_paragraphs = []
        
        for paragraph in paragraphs:
            if self._calculate_similarity(paragraph, reference_content) > 0.6:
                enhanced_paragraph = self._rephrase_paragraph(paragraph)
                enhanced_paragraphs.append(enhanced_paragraph)
            else:
                enhanced_paragraphs.append(paragraph)
        
        return '\n\n'.join(enhanced_paragraphs)
    
    def _enhance_high(self, content: str, reference_content: str) -> str:
        
        main_points = self._extract_main_points(content)
        restructured_content = self._restructure_content(main_points)
        return restructured_content
    
    def _split_into_sentences(self, text: str) -> List[str]:
        
        return re.split(r'[。！？.!?]', text)
    
    def _split_into_paragraphs(self, text: str) -> List[str]:
        
        return text.split('\n\n')
    
    def _extract_key_phrases(self, text: str) -> List[str]:
        
        phrases = re.findall(r'[\u4e00-\u9fa5]{4,}', text)
        return phrases
    
    def _paraphrase_sentence(self, sentence: str) -> str:
        
        synonyms = {
            '喜欢': '喜爱',
            '讨厌': '厌恶',
            '美丽': '漂亮',
            '高兴': '开心',
            '悲伤': '难过',
            '开始': '启动',
            '结束': '完成',
            '增加': '提升',
            '减少': '降低',
            '重要': '关键'
        }
        
        for word, synonym in synonyms.items():
            if word in sentence:
                sentence = sentence.replace(word, synonym)
        
        return sentence
    
    def _rephrase_paragraph(self, paragraph: str) -> str:
        
        sentences = self._split_into_sentences(paragraph)
        rephrased_sentences = [self._paraphrase_sentence(sentence) for sentence in sentences]
        
        if len(rephrased_sentences) > 1:
            random.shuffle(rephrased_sentences)
        
        return '。'.join(rephrased_sentences)
    
    def _extract_main_points(self, text: str) -> List[str]:
        
        sentences = self._split_into_sentences(text)
        main_points = []
        
        for sentence in sentences:
            if len(sentence) > 20:
                main_points.append(sentence)
        
        return main_points
    
    def _restructure_content(self, main_points: List[str]) -> str:
        
        if not main_points:
            return ""
        
        introduction = f"本文将探讨{main_points[0][:20]}...等相关内容。"
        body = '\n\n'.join(main_points[1:])
        conclusion = "通过以上分析，我们可以得出相关结论。"
        
        return f"{introduction}\n\n{body}\n\n{conclusion}"
    
    def batch_enhance_originality(self, content_list: List[str], reference_content: str, enhancement_level: str = 'medium') -> List[Dict[str, Any]]:
        
        results = []
        for content in content_list:
            result = self.enhance_originality(content, reference_content, enhancement_level)
            results.append(result)
        
        return results
    
    def get_originality_trend(self, content_versions: List[str], reference_content: str) -> List[float]:
        
        scores = []
        for version in content_versions:
            analysis = self.analyze_originality(version, reference_content)
            scores.append(analysis['originality_score'])
        
        return scores

if __name__ == "__main__":
    enhancer = OriginalityEnhancer()
    
    reference = "这是一段参考内容，描述了人工智能的发展历程和未来趋势。人工智能技术正在快速发展，影响着我们生活的各个方面。"
    original = "这是一段参考内容，描述了人工智能的发展历程和未来趋势。人工智能技术正在快速发展，影响着我们生活的各个方面。"
    
    analysis = enhancer.analyze_originality(original, reference)
    print("原创性分析:", analysis)
    
    enhanced = enhancer.enhance_originality(original, reference, 'high')
    print("\n增强后:", enhanced)