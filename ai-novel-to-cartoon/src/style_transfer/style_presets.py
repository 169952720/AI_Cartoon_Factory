
"""
风格预设
提供多种艺术风格的预设配置
"""

from dataclasses import dataclass, field
from enum import Enum


class ArtStyle(Enum):
    """艺术风格枚举"""
    ANIME = "anime"
    MANGA = "manga"
    CARTOON = "cartoon"
    REALISTIC = "realistic"
    WATERCOLOR = "watercolor"
    OIL_PAINTING = "oil_painting"
    SKETCH = "sketch"
    PIXEL_ART = "pixel_art"
    VECTOR = "vector"
    CHIBI = "chibi"
    MOE = "moe"
    NOIR = "noir"
    RETRO = "retro"
    CYBERPUNK = "cyberpunk"
    FANTASY = "fantasy"
    STEAMPUNK = "steampunk"


@dataclass
class StylePreset:
    """风格预设"""
    name: str
    style: ArtStyle
    description: str
    parameters: dict = field(default_factory=dict)
    tags: list = field(default_factory=list)


PRESET_STYLES = [
    StylePreset(
        name="日式动漫",
        style=ArtStyle.ANIME,
        description="经典的日式动画风格，明亮的色彩，流畅的线条",
        parameters={
            "color_brightness": 1.2,
            "line_strength": 0.8,
            "shading_style": "cel",
            "edge_detection": "sobel"
        },
        tags=["anime", "japanese", "bright"]
    ),
    StylePreset(
        name="黑白漫画",
        style=ArtStyle.MANGA,
        description="经典的黑白漫画风格，强调线条和阴影",
        parameters={
            "color_mode": "grayscale",
            "line_strength": 1.0,
            "shading_style": "hatching",
            "contrast": 1.3
        },
        tags=["manga", "black_white", "comic"]
    ),
    StylePreset(
        name="美式卡通",
        style=ArtStyle.CARTOON,
        description="夸张的美式卡通风格，鲜明的色彩",
        parameters={
            "color_saturation": 1.3,
            "line_strength": 1.2,
            "exaggeration": 1.5,
            "edge_roundness": 0.8
        },
        tags=["cartoon", "american", "exaggerated"]
    )
]


def get_style_preset(style):
    """获取风格预设"""
    for preset in PRESET_STYLES:
        if preset.style == style:
            return preset
    return PRESET_STYLES[0]


def list_style_presets():
    """列出所有风格预设"""
    return PRESET_STYLES


def search_styles_by_tag(tag):
    """通过标签搜索风格"""
    tag = tag.lower()
    return [preset for preset in PRESET_STYLES if tag in [t.lower() for t in preset.tags]]
