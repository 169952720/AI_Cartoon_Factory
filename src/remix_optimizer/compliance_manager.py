from typing import Dict, List, Tuple, Optional, Any
from dataclasses import dataclass
import re
import json
from datetime import datetime

class ComplianceManager:
    def __init__(self):
        self._compliance_standards = {
            'national_laws': '国家法律法规',
            'platform_rules': '平台规则',
            'industry_standards': '行业标准',
            'ethical_guidelines': '伦理准则'
        }
        
        self._national_laws_patterns = {
            'copyright_law': r'(版权|著作权|知识产权)',
            'content_law': r'(色情|暴力|恐怖|谣言|虚假信息)',
            'personal_info': r'(个人信息|隐私|身份证|手机号)'
        }
        
        self._platform_rules_patterns = {
            'community_guidelines': r'(违规|违法|不良内容|敏感话题)',
            'content_policy': r'(侵权|抄袭|搬运|未经授权)'
        }
    
    def check_compliance(self, content: str, content_type: str = 'text') -> Dict[str, Any]:
        
        compliance_result = {
            'overall_compliance': True,
            'compliance_standards': {},
            'violations': [],
            'recommendations': []
        }
        
        for standard, standard_name in self._compliance_standards.items():
            is_compliant, violations = self._check_standard_compliance(content, standard, content_type)
            compliance_result['compliance_standards'][standard] = {
                'compliant': is_compliant,
                'name': standard_name,
                'violations': violations
            }
            
            if not is_compliant:
                compliance_result['overall_compliance'] = False
                compliance_result['violations'].extend(violations)
        
        compliance_result['recommendations'] = self._generate_compliance_recommendations(compliance_result)
        compliance_result['compliance_score'] = self._calculate_compliance_score(compliance_result)
        
        return compliance_result
    
    def _check_standard_compliance(self, content: str, standard: str, content_type: str) -> Tuple[bool, List[str]]:
        
        if standard == 'national_laws':
            return self._check_national_laws(content, content_type)
        elif standard == 'platform_rules':
            return self._check_platform_rules(content, content_type)
        elif standard == 'industry_standards':
            return self._check_industry_standards(content, content_type)
        elif standard == 'ethical_guidelines':
            return self._check_ethical_guidelines(content, content_type)
        else:
            return True, []
    
    def _check_national_laws(self, content: str, content_type: str) -> Tuple[bool, List[str]]:
        
        violations = []
        
        for law_type, pattern in self._national_laws_patterns.items():
            if re.search(pattern, content):
                if law_type == 'copyright_law':
                    violations.append('可能涉及版权法律问题')
                elif law_type == 'content_law':
                    violations.append('可能包含违法内容')
                elif law_type == 'personal_info':
                    violations.append('可能涉及个人信息保护问题')
        
        return len(violations) == 0, violations
    
    def _check_platform_rules(self, content: str, content_type: str) -> Tuple[bool, List[str]]:
        
        violations = []
        
        for rule_type, pattern in self._platform_rules_patterns.items():
            if re.search(pattern, content):
                if rule_type == 'community_guidelines':
                    violations.append('可能违反社区 guidelines')
                elif rule_type == 'content_policy':
                    violations.append('可能违反内容政策')
        
        return len(violations) == 0, violations
    
    def _check_industry_standards(self, content: str, content_type: str) -> Tuple[bool, List[str]]:
        
        violations = []
        
        industry_standards = [
            '质量标准', '创作规范', '行业准则'
        ]
        
        for standard in industry_standards:
            if standard in content:
                violations.append(f'可能涉及{standard}问题')
        
        return len(violations) == 0, violations
    
    def _check_ethical_guidelines(self, content: str, content_type: str) -> Tuple[bool, List[str]]:
        
        violations = []
        
        ethical_issues = [
            '歧视', '偏见', '侮辱', '恶意攻击',
            '误导', '欺骗', '伤害他人'
        ]
        
        for issue in ethical_issues:
            if issue in content:
                violations.append(f'可能涉及{issue}的伦理问题')
        
        return len(violations) == 0, violations
    
    def _calculate_compliance_score(self, compliance_result: Dict[str, Any]) -> int:
        
        score = 100
        
        for standard, info in compliance_result['compliance_standards'].items():
            if not info['compliant']:
                score -= 25
        
        return max(0, score)
    
    def _generate_compliance_recommendations(self, compliance_result: Dict[str, Any]) -> List[str]:
        
        recommendations = []
        
        if not compliance_result['overall_compliance']:
            recommendations.append('请修改违规内容，确保符合所有合规标准')
            
            for standard, info in compliance_result['compliance_standards'].items():
                if not info['compliant']:
                    recommendations.append(f'请特别注意{info["name"]}的要求')
        else:
            recommendations.append('内容符合所有合规标准，可以正常使用')
        
        recommendations.append('建议定期检查合规标准的更新')
        
        return recommendations
    
    def generate_compliance_report(self, compliance_result: Dict[str, Any]) -> Dict[str, Any]:
        
        report = {
            'report_id': f'COMPLIANCE_{datetime.now().strftime("%Y%m%d_%H%M%S")}',
            'timestamp': datetime.now().isoformat(),
            'overall_compliance': compliance_result['overall_compliance'],
            'compliance_score': compliance_result['compliance_score'],
            'detailed_analysis': compliance_result['compliance_standards'],
            'violations': compliance_result['violations'],
            'recommendations': compliance_result['recommendations'],
            'next_steps': self._generate_next_steps(compliance_result)
        }
        
        return report
    
    def _generate_next_steps(self, compliance_result: Dict[str, Any]) -> List[str]:
        
        next_steps = []
        
        if not compliance_result['overall_compliance']:
            next_steps.append('1. 仔细审查违规内容')
            next_steps.append('2. 根据建议修改内容')
            next_steps.append('3. 重新进行合规检查')
            next_steps.append('4. 确保修改后符合所有标准')
        else:
            next_steps.append('1. 保留合规报告作为记录')
            next_steps.append('2. 定期更新合规检查')
            next_steps.append('3. 继续保持合规创作')
        
        return next_steps
    
    def batch_check_compliance(self, content_list: List[str], content_type: str = 'text') -> List[Dict[str, Any]]:
        
        results = []
        for content in content_list:
            result = self.check_compliance(content, content_type)
            results.append(result)
        
        return results
    
    def compare_compliance_results(self, compliance_results: List[Dict[str, Any]]) -> Dict[str, Any]:
        
        if not compliance_results:
            return {}
        
        comparison = {
            'most_compliant': max(compliance_results, key=lambda x: x['compliance_score']),
            'least_compliant': min(compliance_results, key=lambda x: x['compliance_score']),
            'average_score': sum(r['compliance_score'] for r in compliance_results) / len(compliance_results),
            'compliance_distribution': {
                'fully_compliant': sum(1 for r in compliance_results if r['overall_compliance']),
                'non_compliant': sum(1 for r in compliance_results if not r['overall_compliance'])
            }
        }
        
        return comparison
    
    def get_compliance_summary(self, compliance_result: Dict[str, Any]) -> str:
        
        summary = f"合规检查结果：{'合规' if compliance_result['overall_compliance'] else '不合规'}\n"
        summary += f"合规评分：{compliance_result['compliance_score']}/100\n"
        summary += "合规标准检查：\n"
        
        for standard, info in compliance_result['compliance_standards'].items():
            status = '符合' if info['compliant'] else '不符合'
            summary += f"- {info['name']}: {status}\n"
        
        if compliance_result['violations']:
            summary += "\n违规项：\n"
            for violation in compliance_result['violations'][:5]:
                summary += f"- {violation}\n"
            if len(compliance_result['violations']) > 5:
                summary += f"- 等{len(compliance_result['violations']) - 5}项\n"
        
        if compliance_result['recommendations']:
            summary += "\n建议：\n"
            for recommendation in compliance_result['recommendations'][:3]:
                summary += f"- {recommendation}\n"
        
        return summary
    
    def update_compliance_standards(self, new_standards: Dict[str, str]) -> Dict[str, Any]:
        
        self._compliance_standards.update(new_standards)
        return {
            'status': 'success',
            'updated_standards': self._compliance_standards
        }

if __name__ == "__main__":
    manager = ComplianceManager()
    
    test_content = "这是一段正常的内容，没有违规信息。"
    compliance_result = manager.check_compliance(test_content)
    
    print("合规检查结果:")
    print(json.dumps(compliance_result, ensure_ascii=False, indent=2))
    
    print("\n合规报告:")
    report = manager.generate_compliance_report(compliance_result)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    
    print("\n合规摘要:")
    print(manager.get_compliance_summary(compliance_result))