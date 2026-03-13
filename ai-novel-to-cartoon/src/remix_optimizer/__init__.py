#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
二创优化模块
负责对生成的内容进行二创优化，包括版权检测、原创性增强、质量控制等
"""

from .copyright_checker import CopyrightChecker

# 尝试导入其他模块，如果不存在则跳过
try:
    from .quality_controller import QualityController
except ImportError:
    pass

try:
    from .originality_enhancer import OriginalityEnhancer
except ImportError:
    pass

try:
    from .risk_assessor import RiskAssessor
except ImportError:
    pass

try:
    from .compliance_manager import ComplianceManager
except ImportError:
    pass

try:
    from .remix_generator import RemixGenerator
except ImportError:
    pass

try:
    from .style_transformer import StyleTransformer
except ImportError:
    pass

try:
    from .element_mixer import ElementMixer
except ImportError:
    pass

try:
    from .remix_validator import RemixValidator
except ImportError:
    pass

__all__ = [
    "CopyrightChecker"
]

# 动态添加存在的模块到__all__
if 'QualityController' in locals():
    __all__.append("QualityController")
if 'OriginalityEnhancer' in locals():
    __all__.append("OriginalityEnhancer")
if 'RiskAssessor' in locals():
    __all__.append("RiskAssessor")
if 'ComplianceManager' in locals():
    __all__.append("ComplianceManager")
if 'RemixGenerator' in locals():
    __all__.append("RemixGenerator")
if 'StyleTransformer' in locals():
    __all__.append("StyleTransformer")
if 'ElementMixer' in locals():
    __all__.append("ElementMixer")
if 'RemixValidator' in locals():
    __all__.append("RemixValidator")

__version__ = "1.0.0"
