#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
高级漫剧生成器
集成版权检查、原创性增强和质量控制功能
"""

import os
import json
import logging

# 添加项目根目录到路径
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.ai_comic_director import AIComicDirector

logger = logging.getLogger(__name__)


class AdvancedComicGenerator:
    """高级漫剧生成器"""
    
    def __init__(self):
        self.director = AIComicDirector()
    
    def generate_series(
        self,
        series_title,
        episode_count=3,
        enable_optimization=True
    ):
        """生成系列漫剧"""
        
        results = []
        
        for episode in range(1, episode_count + 1):
            print("\nGenerating episode %d/%d..." % (episode, episode_count))
            
            # 创建项目（如果是第一集）
            if episode == 1:
                self.director.create_comic_project(
                    title=series_title,
                    episode_count=episode_count
                )
            
            # 生成剧本
            script = self.director.generate_episode_script(episode)
            
            # 版权检查
            if enable_optimization:
                self._optimize_content(script, episode)
            
            # 生成内容
            result = self.director.generate_episode_content(episode)
            results.append(result)
            
            # 质量检查
            if enable_optimization:
                quality_report = self._check_quality(result, episode)
                if quality_report["needs_improvement"]:
                    print("  Episode %d needs improvement: %s" % (episode, quality_report["issues"]))
        
        return {
            "series_title": series_title,
            "episode_count": episode_count,
            "results": results
        }
    
    def _optimize_content(self, script, episode_number):
        """优化内容"""
        try:
            from src.remix_optimizer.copyright_checker import CopyrightChecker
            from src.remix_optimizer.originality_enhancer import OriginalityEnhancer
            
            checker = CopyrightChecker()
            enhancer = OriginalityEnhancer()
            
            # 版权检查
            risk_report = checker.check_copyright_risk(script, "script")
            
            if risk_report.get("risk_summary", {}).get("overall_risk") in ["high", "critical"]:
                print("  Episode %d has copyright risk, optimizing..." % episode_number)
                
                # 原创性增强
                enhanced_script = enhancer.enhance_originality(script, "script")
                
                # 保存优化后的剧本
                if self.director.current_project:
                    project_id = self.director.current_project["project_id"]
                    assets_dir = self._get_assets_dir()
                    project_dir = os.path.join(assets_dir, "projects", project_id)
                    enhanced_file = os.path.join(project_dir, "episode_%d_script_enhanced.json" % episode_number)
                    
                    with open(enhanced_file, 'w', encoding='utf-8') as f:
                        json.dump(enhanced_script, f, ensure_ascii=False, indent=2)
                    
                    print("  Optimized script saved: %s" % enhanced_file)
        except Exception as e:
            logger.error("Content optimization failed: %s", e)
            print("  Content optimization skipped: %s" % e)
    
    def _check_quality(self, result, episode_number):
        """质量检查"""
        try:
            from src.remix_optimizer.quality_controller import QualityController
            
            controller = QualityController()
            
            # 评估视觉质量
            visual_quality = controller.evaluate_content_quality(
                result.get("visual_results", {}),
                "visual"
            )
            
            # 评估音频质量
            audio_quality = controller.evaluate_content_quality(
                result.get("audio_results", {}),
                "audio"
            )
            
            visual_score = visual_quality.get("overall_score", 0.5)
            audio_score = audio_quality.get("overall_score", 0.5)
            
            needs_improvement = (
                visual_score < 0.7 or
                audio_score < 0.7
            )
            
            issues = []
            if visual_score < 0.7:
                issues.append("视觉质量需要提升")
            if audio_score < 0.7:
                issues.append("音频质量需要提升")
            
            return {
                "episode_number": episode_number,
                "visual_score": visual_score,
                "audio_score": audio_score,
                "needs_improvement": needs_improvement,
                "issues": issues
            }
        except Exception as e:
            logger.error("Quality check failed: %s", e)
            return {
                "episode_number": episode_number,
                "visual_score": 0.5,
                "audio_score": 0.5,
                "needs_improvement": False,
                "issues": []
            }
    
    def _get_assets_dir(self):
        """获取assets目录路径"""
        try:
            from config import config
            return config.ASSETS_DIR
        except ImportError:
            return './assets'


def generate_sample_series():
    """生成示例系列漫剧"""
    print("=" * 80)
    print("Advanced Comic Generator - Series Generation Example")
    print("=" * 80)
    
    generator = AdvancedComicGenerator()
    
    # 生成3集系列漫剧
    result = generator.generate_series(
        series_title="神秘森林冒险系列",
        episode_count=3,
        enable_optimization=True
    )
    
    print("\n" + "=" * 80)
    print("Series generation completed!")
    print("=" * 80)
    
    print("\nSeries title: %s" % result["series_title"])
    print("Episode count: %d" % result["episode_count"])
    
    # 保存生成报告
    assets_dir = generator._get_assets_dir()
    report_dir = os.path.join(assets_dir, "reports")
    os.makedirs(report_dir, exist_ok=True)
    
    report_file = os.path.join(report_dir, "series_generation_report.json")
    with open(report_file, 'w', encoding='utf-8') as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    
    print("\nGeneration report saved: %s" % report_file)
    
    return result


if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    generate_sample_series()
