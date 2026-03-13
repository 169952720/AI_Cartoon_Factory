
"""
翻译器
支持文本翻译、剧本翻译
"""

import logging
from dataclasses import dataclass

from .i18n_manager import Language

logger = logging.getLogger(__name__)


@dataclass
class TranslationResult:
    """翻译结果"""
    success: bool
    source_text: str
    translated_text: str
    source_language: Language
    target_language: Language
    confidence: float = 0.0
    error: str = None


class Translator:
    """翻译器"""

    def __init__(self):
        self._translation_cache = {}

    def translate(self, text, source_language, target_language):
        """翻译文本"""
        cache_key = f"{text}:{source_language.value}:{target_language.value}"
        
        if cache_key in self._translation_cache:
            return self._translation_cache[cache_key]
        
        try:
            translated_text = self._do_translate(text, source_language, target_language)
            
            result = TranslationResult(
                success=True,
                source_text=text,
                translated_text=translated_text,
                source_language=source_language,
                target_language=target_language,
                confidence=0.9
            )
            
            self._translation_cache[cache_key] = result
            
            logger.info(f"翻译成功: {source_language.value} -&gt; {target_language.value}")
            return result
            
        except Exception as e:
            logger.error(f"翻译失败: {e}")
            return TranslationResult(
                success=False,
                source_text=text,
                translated_text=text,
                source_language=source_language,
                target_language=target_language,
                error=str(e)
            )

    def _do_translate(self, text, source_language, target_language):
        """执行翻译（模拟实现）"""
        translations = {
            (Language.ZH_CN, Language.EN_US): self._zh_to_en,
            (Language.EN_US, Language.ZH_CN): self._en_to_zh,
        }
        
        translator = translations.get((source_language, target_language))
        
        if translator:
            return translator(text)
        
        return text

    def _zh_to_en(self, text):
        """中文转英文（模拟）"""
        return f"[English translation: {text}"

    def _en_to_zh(self, text):
        """英文转中文（模拟）"""
        return f"[中文翻译]: {text}"

    def translate_batch(self, texts, source_language, target_language):
        """批量翻译"""
        results = []
        for text in texts:
            result = self.translate(text, source_language, target_language)
            results.append(result)
        return results

    def clear_cache(self):
        """清空翻译缓存"""
        self._translation_cache.clear()
        logger.info("翻译缓存已清空")

    def get_cache_size(self):
        """获取缓存大小"""
        return len(self._translation_cache)
