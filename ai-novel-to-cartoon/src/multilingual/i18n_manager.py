
"""
国际化管理器
支持多语言切换、翻译、本地化
"""

import os
import json
import logging
from dataclasses import dataclass
from enum import Enum
from pathlib import Path
from threading import Lock

logger = logging.getLogger(__name__)


class Language(Enum):
    """支持的语言"""
    ZH_CN = "zh-CN"
    ZH_TW = "zh-TW"
    EN_US = "en-US"
    EN_GB = "en-GB"
    JA_JP = "ja-JP"
    KO_KR = "ko-KR"
    FR_FR = "fr-FR"
    DE_DE = "de-DE"
    ES_ES = "es-ES"
    PT_BR = "pt-BR"
    RU_RU = "ru-RU"
    AR_SA = "ar-SA"


LANGUAGE_NAMES = {
    Language.ZH_CN: "简体中文",
    Language.ZH_TW: "繁體中文",
    Language.EN_US: "English (US)",
    Language.EN_GB: "English (UK)",
    Language.JA_JP: "日本語",
    Language.KO_KR: "한국어",
    Language.FR_FR: "Français",
    Language.DE_DE: "Deutsch",
    Language.ES_ES: "Español",
    Language.PT_BR: "Português",
    Language.RU_RU: "Русский",
    Language.AR_SA: "العربية"
}


@dataclass
class Translation:
    """翻译条目"""
    key: str
    value: str
    language: Language
    context: str = None


class I18nManager:
    """国际化管理器"""

    def __init__(self, translations_dir='./assets/translations', default_language=Language.ZH_CN):
        self.translations_dir = Path(translations_dir)
        self.translations_dir.mkdir(parents=True, exist_ok=True)
        
        self.default_language = default_language
        self.current_language = default_language
        
        self._translations = {}
        self._lock = Lock()
        
        self._load_default_translations()
        self._load_translations()

    def _load_default_translations(self):
        """加载默认翻译"""
        self._translations[self.default_language] = {}
        
        default_translations = {
            "app.title": "AI漫剧生成系统",
            "app.subtitle": "让AI为您创作精彩漫剧",
            "nav.home": "主页",
            "nav.create": "创建漫剧",
            "nav.projects": "项目管理",
            "nav.settings": "设置",
            "common.loading": "加载中...",
            "common.success": "成功",
            "common.error": "错误",
            "common.confirm": "确认",
            "common.cancel": "取消",
            "common.save": "保存",
            "common.delete": "删除"
        }
        
        self._translations[self.default_language].update(default_translations)

    def _load_translations(self):
        """加载翻译文件"""
        for lang in Language:
            if lang == self.default_language:
                continue
            
            file_path = self.translations_dir / f"{lang.value}.json"
            if file_path.exists():
                try:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        self._translations[lang] = json.load(f)
                    logger.info(f"加载翻译文件: {lang.value}")
                except Exception as e:
                    logger.error(f"加载翻译文件失败: {lang.value} - {e}")
                    self._translations[lang] = {}

    def set_language(self, language):
        """设置当前语言"""
        with self._lock:
            self.current_language = language
            logger.info(f"切换语言到: {language.value}")

    def get_language(self):
        """获取当前语言"""
        return self.current_language

    def t(self, key, **kwargs):
        """翻译文本"""
        with self._lock:
            translations = self._translations.get(self.current_language, {})
            text = translations.get(key)
            
            if text is None:
                default_translations = self._translations.get(self.default_language, {})
                text = default_translations.get(key, key)
            
            if kwargs:
                try:
                    text = text.format(**kwargs)
                except KeyError:
                    pass
            
            return text

    def get_available_languages(self):
        """获取可用语言列表"""
        return list(Language)

    def get_language_name(self, language):
        """获取语言名称"""
        return LANGUAGE_NAMES.get(language, language.value)
