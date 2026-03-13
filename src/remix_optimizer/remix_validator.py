from typing import Dict, List, Tuple, Optional, Any
from dataclasses import dataclass
import json
from datetime import datetime

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from copyright_checker import CopyrightChecker
from quality_controller import QualityController
from originality_enhancer import OriginalityEnhancer
from risk_assessor import RiskAssessor
from compliance_manager import ComplianceManager

class RemixValidator:
    def __init__(self):
        self._copyright_checker = CopyrightChecker()
        self._quality_controller = QualityController()
        self._originality_enhancer = OriginalityEnhancer()
        self._risk_assessor = RiskAssessor()
        self._compliance_manager = ComplianceManager()
        
        self._validation_history = []
    
    def validate_remix(self, remix_content: str, original_content: str, content_type: str = 'text') -> Dict[str, Any]:
        
        validation_result = {
            'overall_validation': True,
            'checks': {},
            'issues': [],
            'recommendations': [],
            'validation_score': 0
        }
        
        copyright_check = self._check_copyright(remix_content, original_content, content_type)
        validation_result['checks']['copyright'] = copyright_check
        if not copyright_check['passed']:
            validation_result['overall_validation'] = False
            validation_result['issues'].extend(copyright_check['issues'])
        
        quality_check = self._check_quality(remix_content, content_type)
        validation_result['checks']['quality'] = quality_check
        if quality_check['quality_level'] == '低':
            validation_result['overall_validation'] = False
            validation_result['issues'].append(f'质量问题: {quality_check["quality_level"]}质量')
        
        originality_check = self._check_originality(remix_content, original_content)
        validation_result['checks']['originality'] = originality_check
        if originality_check['originality_score'] < 30:
            validation_result['overall_validation'] = False
            validation_result['issues'].append(f'原创性问题: 原创性得分过低')
        
        risk_check = self._check_risk(remix_content, content_type)
        validation_result['checks']['risk'] = risk_check
        if risk_check['risk_level'] in ['高风险', '中等风险']:
            validation_result['overall_validation'] = False
            validation_result['issues'].append(f'风险问题: {risk_check["risk_level"]}')
        
        compliance_check = self._check_compliance(remix_content, content_type)
        validation_result['checks']['compliance'] = compliance_check
        if not compliance_check['overall_compliance']:
            validation_result['overall_validation'] = False
            validation_result['issues'].extend(compliance_check['violations'])
        
        validation_result['validation_score'] = self._calculate_validation_score(validation_result)
        validation_result['recommendations'] = self._generate_validation_recommendations(validation_result)
        
        self._add_to_history(remix_content, original_content, content_type, validation_result)
        
        return validation_result
    
    def _check_copyright(self, remix_content: str, original_content: str, content_type: str) -> Dict[str, Any]:
        
        result = self._copyright_checker.check_copyright(remix_content, original_content, content_type)
        
        return {
            'passed': result['copyright_status'] == '安全',
            'status': result['copyright_status'],
            'issues': result.get('issues', []),
            'details': result
        }
    
    def _check_quality(self, remix_content: str, content_type: str) -> Dict[str, Any]:
        
        result = self._quality_controller.evaluate_quality(remix_content, content_type)
        
        return {
            'quality_score': result['quality_score'],
            'quality_level': result['quality_level'],
            'details': result
        }
    
    def _check_originality(self, remix_content: str, original_content: str) -> Dict[str, Any]:
        
        result = self._originality_enhancer.analyze_originality(remix_content, original_content)
        
        return {
            'originality_score': result['originality_score'],
            'similarity_percentage': result['similarity_percentage'],
            'details': result
        }
    
    def _check_risk(self, remix_content: str, content_type: str) -> Dict[str, Any]:
        
        result = self._risk_assessor.assess_risk(remix_content, content_type)
        
        return {
            'risk_score': result['overall_risk'],
            'risk_level': result['risk_level'],
            'details': result
        }
    
    def _check_compliance(self, remix_content: str, content_type: str) -> Dict[str, Any]:
        
        result = self._compliance_manager.check_compliance(remix_content, content_type)
        
        return {
            'overall_compliance': result['overall_compliance'],
            'compliance_score': result['compliance_score'],
            'violations': result['violations'],
            'details': result
        }
    
    def _calculate_validation_score(self, validation_result: Dict[str, Any]) -> int:
        
        score = 100
        
        if not validation_result['checks']['copyright']['passed']:
            score -= 25
        
        quality_level = validation_result['checks']['quality']['quality_level']
        if quality_level == '低':
            score -= 20
        elif quality_level == '中':
            score -= 10
        
        originality_score = validation_result['checks']['originality']['originality_score']
        if originality_score < 30:
            score -= 25
        elif originality_score < 60:
            score -= 15
        
        risk_level = validation_result['checks']['risk']['risk_level']
        if risk_level == '高风险':
            score -= 25
        elif risk_level == '中等风险':
            score -= 15
        
        if not validation_result['checks']['compliance']['overall_compliance']:
            score -= 25
        
        return max(0, score)
    
    def _generate_validation_recommendations(self, validation_result: Dict[str, Any]) -> List[str]:
        
        recommendations = []
        
        if not validation_result['checks']['copyright']['passed']:
            recommendations.append('请解决版权问题，确保内容合规')
        
        quality_level = validation_result['checks']['quality']['quality_level']
        if quality_level == '低':
            recommendations.append('请提高内容质量，参考质量控制建议')
        
        originality_score = validation_result['checks']['originality']['originality_score']
        if originality_score < 30:
            recommendations.append('请提高原创性，增加独特内容')
        
        risk_level = validation_result['checks']['risk']['risk_level']
        if risk_level in ['高风险', '中等风险']:
            recommendations.append('请降低风险，修改高风险内容')
        
        if not validation_result['checks']['compliance']['overall_compliance']:
            recommendations.append('请确保内容符合所有合规标准')
        
        if validation_result['overall_validation']:
            recommendations.append('内容验证通过，可以正常使用')
        
        return recommendations
    
    def generate_validation_report(self, validation_result: Dict[str, Any]) -> Dict[str, Any]:
        
        report = {
            'report_id': f'VALIDATION_{datetime.now().strftime("%Y%m%d_%H%M%S")}',
            'timestamp': datetime.now().isoformat(),
            'overall_result': '通过' if validation_result['overall_validation'] else '不通过',
            'validation_score': validation_result['validation_score'],
            'detailed_checks': validation_result['checks'],
            'issues': validation_result['issues'],
            'recommendations': validation_result['recommendations'],
            'next_steps': self._generate_next_steps(validation_result)
        }
        
        return report
    
    def _generate_next_steps(self, validation_result: Dict[str, Any]) -> List[str]:
        
        next_steps = []
        
        if not validation_result['overall_validation']:
            next_steps.append('1. 按照建议修改内容')
            next_steps.append('2. 重新进行验证')
            next_steps.append('3. 确保所有问题都已解决')
        else:
            next_steps.append('1. 保留验证报告作为记录')
            next_steps.append('2. 定期重新验证内容')
            next_steps.append('3. 继续保持高质量创作')
        
        return next_steps
    
    def batch_validate_remix(self, remix_contents: List[str], original_contents: List[str], content_type: str = 'text') -> List[Dict[str, Any]]:
        
        if len(remix_contents) != len(original_contents):
            return [{
                'status': 'error',
                'message': '二创内容和原始内容数量不匹配'
            }]
        
        results = []
        for remix, original in zip(remix_contents, original_contents):
            result = self.validate_remix(remix, original, content_type)
            results.append(result)
        
        return results
    
    def compare_validations(self, validation_results: List[Dict[str, Any]]) -> Dict[str, Any]:
        
        if not validation_results:
            return {}
        
        comparison = {
            'best_validation': max(validation_results, key=lambda x: x['validation_score']),
            'worst_validation': min(validation_results, key=lambda x: x['validation_score']),
            'average_score': sum(r['validation_score'] for r in validation_results) / len(validation_results),
            'pass_rate': sum(1 for r in validation_results if r['overall_validation']) / len(validation_results) * 100,
            'common_issues': self._identify_common_issues(validation_results)
        }
        
        return comparison
    
    def _identify_common_issues(self, validation_results: List[Dict[str, Any]]) -> List[str]:
        
        all_issues = []
        for result in validation_results:
            all_issues.extend(result['issues'])
        
        issue_counts = {}
        for issue in all_issues:
            issue_counts[issue] = issue_counts.get(issue, 0) + 1
        
        common_issues = [issue for issue, count in issue_counts.items() if count > 1]
        return common_issues
    
    def get_validation_summary(self, validation_result: Dict[str, Any]) -> str:
        
        summary = f"验证结果：{'通过' if validation_result['overall_validation'] else '不通过'}\n"
        summary += f"验证评分：{validation_result['validation_score']}/100\n"
        summary += "详细检查：\n"
        
        for check_name, check_result in validation_result['checks'].items():
            if check_name == 'copyright':
                status = '通过' if check_result['passed'] else '不通过'
                summary += f"- 版权检查: {status}\n"
            elif check_name == 'quality':
                summary += f"- 质量检查: {check_result['quality_level']}质量 ({check_result['quality_score']}分)\n"
            elif check_name == 'originality':
                summary += f"- 原创性检查: {check_result['originality_score']}分\n"
            elif check_name == 'risk':
                summary += f"- 风险检查: {check_result['risk_level']}\n"
            elif check_name == 'compliance':
                status = '通过' if check_result['overall_compliance'] else '不通过'
                summary += f"- 合规检查: {status}\n"
        
        if validation_result['issues']:
            summary += "\n问题：\n"
            for issue in validation_result['issues'][:5]:
                summary += f"- {issue}\n"
            if len(validation_result['issues']) > 5:
                summary += f"- 等{len(validation_result['issues']) - 5}项\n"
        
        if validation_result['recommendations']:
            summary += "\n建议：\n"
            for recommendation in validation_result['recommendations'][:3]:
                summary += f"- {recommendation}\n"
        
        return summary
    
    def _add_to_history(self, remix_content: str, original_content: str, content_type: str, validation_result: Dict[str, Any]) -> None:
        
        history_item = {
            'id': f'VALIDATION_{datetime.now().strftime("%Y%m%d_%H%M%S")}',
            'timestamp': datetime.now().isoformat(),
            'remix_content': remix_content,
            'original_content': original_content,
            'content_type': content_type,
            'validation_result': validation_result
        }
        
        self._validation_history.append(history_item)
        if len(self._validation_history) > 100:
            self._validation_history.pop(0)
    
    def get_validation_history(self, limit: int = 10) -> List[Dict[str, Any]]:
        
        return self._validation_history[-limit:]
    
    def clear_history(self) -> Dict[str, Any]:
        
        self._validation_history.clear()
        return {
            'status': 'success',
            'message': '验证历史已清空'
        }

if __name__ == "__main__":
    validator = RemixValidator()
    
    original_content = "这是原始内容，描述了人工智能的发展历程。"
    remix_content = "这是二创内容，讲述了AI技术的演进过程，包含了许多新的见解和分析。"
    
    print("二创验证测试:")
    validation_result = validator.validate_remix(remix_content, original_content)
    print(json.dumps(validation_result, ensure_ascii=False, indent=2))
    
    print("\n验证报告:")
    report = validator.generate_validation_report(validation_result)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    
    print("\n验证摘要:")
    summary = validator.get_validation_summary(validation_result)
    print(summary)