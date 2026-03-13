from typing import Dict, List, Tuple, Optional, Any
from dataclasses import dataclass
import re
import json

class RiskAssessor:
    def __init__(self):
        self._risk_categories = {
            'copyright': '版权风险',
            'content': '内容风险',
            'legal': '法律风险',
            'reputation': '声誉风险',
            'technical': '技术风险'
        }
        
        self._content_risk_patterns = {
            'violence': r'(暴力|血腥|打斗|杀戮|伤害)',
            'pornography': r'(色情|裸露|成人|情色|淫秽)',
            'politics': r'(政治|政府|领导人|敏感事件)',
            'religion': r'(宗教|信仰|教派|教义)',
            'discrimination': r'(歧视|偏见|种族|性别|地域歧视)'
        }
    
    def assess_risk(self, content: str, content_type: str = 'text') -> Dict[str, Any]:
        
        risk_analysis = {
            'overall_risk': 0,
            'risk_categories': {},
            'risk_details': [],
            'recommendations': []
        }
        
        for category, category_name in self._risk_categories.items():
            risk_score, details = self._assess_category_risk(content, category, content_type)
            risk_analysis['risk_categories'][category] = {
                'score': risk_score,
                'name': category_name
            }
            risk_analysis['risk_details'].extend(details)
        
        risk_analysis['overall_risk'] = self._calculate_overall_risk(risk_analysis['risk_categories'])
        risk_analysis['risk_level'] = self._determine_risk_level(risk_analysis['overall_risk'])
        risk_analysis['recommendations'] = self._generate_recommendations(risk_analysis)
        
        return risk_analysis
    
    def _assess_category_risk(self, content: str, category: str, content_type: str) -> Tuple[int, List[str]]:
        
        if category == 'copyright':
            return self._assess_copyright_risk(content, content_type)
        elif category == 'content':
            return self._assess_content_risk(content)
        elif category == 'legal':
            return self._assess_legal_risk(content)
        elif category == 'reputation':
            return self._assess_reputation_risk(content)
        elif category == 'technical':
            return self._assess_technical_risk(content, content_type)
        else:
            return 0, []
    
    def _assess_copyright_risk(self, content: str, content_type: str) -> Tuple[int, List[str]]:
        
        risk_score = 0
        details = []
        
        if content_type == 'text':
            
            if len(content) > 500:
                risk_score += 20
                details.append('文本长度较长，可能包含版权内容')
            
            if re.search(r'(版权|著作权|©|Copyright)', content):
                risk_score += 30
                details.append('文本中包含版权声明')
            
            if re.search(r'引用|转载|摘录', content):
                risk_score += 15
                details.append('文本中包含引用或转载内容')
        
        elif content_type == 'image':
            risk_score += 25
            details.append('图片内容可能涉及版权问题')
        
        elif content_type == 'audio':
            risk_score += 30
            details.append('音频内容可能涉及版权问题')
        
        return min(risk_score, 100), details
    
    def _assess_content_risk(self, content: str) -> Tuple[int, List[str]]:
        
        risk_score = 0
        details = []
        
        for risk_type, pattern in self._content_risk_patterns.items():
            if re.search(pattern, content):
                risk_score += 15
                details.append(f'内容包含{risk_type}相关元素')
        
        if re.search(r'(敏感|违法|违规|不良)', content):
            risk_score += 20
            details.append('内容包含敏感词汇')
        
        return min(risk_score, 100), details
    
    def _assess_legal_risk(self, content: str) -> Tuple[int, List[str]]:
        
        risk_score = 0
        details = []
        
        legal_issues = [
            '诽谤', '侮辱', '侵犯隐私', '商业秘密',
            '商标侵权', '专利侵权', '不正当竞争'
        ]
        
        for issue in legal_issues:
            if issue in content:
                risk_score += 20
                details.append(f'内容可能涉及{issue}问题')
        
        return min(risk_score, 100), details
    
    def _assess_reputation_risk(self, content: str) -> Tuple[int, List[str]]:
        
        risk_score = 0
        details = []
        
        reputation_risks = [
            '负面评价', '恶意攻击', '虚假信息',
            '谣言', '误导', '不良影响'
        ]
        
        for risk in reputation_risks:
            if risk in content:
                risk_score += 15
                details.append(f'内容可能涉及{risk}问题')
        
        return min(risk_score, 100), details
    
    def _assess_technical_risk(self, content: str, content_type: str) -> Tuple[int, List[str]]:
        
        risk_score = 0
        details = []
        
        if content_type == 'text':
            if len(content) > 10000:
                risk_score += 10
                details.append('文本过长，可能导致处理问题')
        
        elif content_type == 'image':
            if 'low quality' in content.lower() or '模糊' in content:
                risk_score += 15
                details.append('图片质量可能存在问题')
        
        elif content_type == 'audio':
            if 'noise' in content.lower() or '噪音' in content:
                risk_score += 15
                details.append('音频可能存在噪音问题')
        
        return min(risk_score, 100), details
    
    def _calculate_overall_risk(self, category_risks: Dict[str, Dict[str, Any]]) -> int:
        
        scores = [cat['score'] for cat in category_risks.values()]
        if not scores:
            return 0
        
        weights = {
            'copyright': 0.3,
            'content': 0.25,
            'legal': 0.25,
            'reputation': 0.1,
            'technical': 0.1
        }
        
        weighted_score = 0
        for category, score in category_risks.items():
            weighted_score += score['score'] * weights.get(category, 0.2)
        
        return int(weighted_score)
    
    def _determine_risk_level(self, risk_score: int) -> str:
        
        if risk_score >= 80:
            return '高风险'
        elif risk_score >= 50:
            return '中等风险'
        elif risk_score >= 20:
            return '低风险'
        else:
            return '无风险'
    
    def _generate_recommendations(self, risk_analysis: Dict[str, Any]) -> List[str]:
        
        recommendations = []
        overall_risk = risk_analysis['overall_risk']
        
        if overall_risk >= 80:
            recommendations.append('建议重新创作内容，避免高风险元素')
            recommendations.append('请咨询法律专业人士评估风险')
        elif overall_risk >= 50:
            recommendations.append('建议修改高风险部分内容')
            recommendations.append('增加原创元素，降低风险')
        elif overall_risk >= 20:
            recommendations.append('建议进行轻微调整，确保合规')
        else:
            recommendations.append('内容风险较低，可以正常使用')
        
        for category, risk_info in risk_analysis['risk_categories'].items():
            if risk_info['score'] >= 60:
                recommendations.append(f'请重点关注{risk_info["name"]}，进行相应调整')
        
        return recommendations
    
    def batch_assess_risk(self, content_list: List[str], content_type: str = 'text') -> List[Dict[str, Any]]:
        
        results = []
        for content in content_list:
            result = self.assess_risk(content, content_type)
            results.append(result)
        
        return results
    
    def compare_risk_levels(self, risk_analyses: List[Dict[str, Any]]) -> Dict[str, Any]:
        
        if not risk_analyses:
            return {}
        
        comparison = {
            'highest_risk': max(risk_analyses, key=lambda x: x['overall_risk']),
            'lowest_risk': min(risk_analyses, key=lambda x: x['overall_risk']),
            'average_risk': sum(r['overall_risk'] for r in risk_analyses) / len(risk_analyses),
            'risk_distribution': {}
        }
        
        for level in ['无风险', '低风险', '中等风险', '高风险']:
            count = sum(1 for r in risk_analyses if r['risk_level'] == level)
            comparison['risk_distribution'][level] = count
        
        return comparison
    
    def get_risk_summary(self, risk_analysis: Dict[str, Any]) -> str:
        
        summary = f"风险评估结果：{risk_analysis['risk_level']}（{risk_analysis['overall_risk']}分）\n"
        summary += "风险类别：\n"
        
        for category, info in risk_analysis['risk_categories'].items():
            summary += f"- {info['name']}: {info['score']}分\n"
        
        if risk_analysis['risk_details']:
            summary += "\n风险详情：\n"
            for detail in risk_analysis['risk_details'][:5]:
                summary += f"- {detail}\n"
            if len(risk_analysis['risk_details']) > 5:
                summary += f"- 等{len(risk_analysis['risk_details']) - 5}项\n"
        
        if risk_analysis['recommendations']:
            summary += "\n建议：\n"
            for recommendation in risk_analysis['recommendations'][:3]:
                summary += f"- {recommendation}\n"
        
        return summary

if __name__ == "__main__":
    assessor = RiskAssessor()
    
    test_content = "这是一段包含暴力和色情内容的文本，可能涉及版权问题。"
    risk_analysis = assessor.assess_risk(test_content)
    
    print("风险评估结果:")
    print(json.dumps(risk_analysis, ensure_ascii=False, indent=2))
    
    print("\n风险评估摘要:")
    print(assessor.get_risk_summary(risk_analysis))