# safety_check.py
from typing import Tuple, List, Dict
from config import SAFETY_KEYWORDS, RISK_LEVELS, CRISIS_RESPONSE, CRISIS_HOTLINES

class SafetyChecker:
    """
    安全检测器
    三级风险分级，危机干预响应
    """
    
    def __init__(self):
        self.keywords = SAFETY_KEYWORDS
        self.risk_levels = RISK_LEVELS
        
    def check_risk(self, text: str) -> Tuple[str, str, float]:
        """
        检测风险等级
        返回: (风险等级, 风险描述, 置信度)
        """
        text_lower = text.lower()
        risk_score = 0
        matched_keywords = []
        
        # 关键词匹配
        for keyword in self.keywords:
            if keyword in text_lower:
                risk_score += 1
                matched_keywords.append(keyword)
        
        # 风险分级
        if risk_score >= 3:
            return "HIGH", RISK_LEVELS["HIGH"], 0.95
        elif risk_score >= 1:
            return "MEDIUM", RISK_LEVELS["MEDIUM"], 0.7
        else:
            return "LOW", RISK_LEVELS["LOW"], 0.0
    
    def get_crisis_response(self) -> str:
        """获取危机干预响应"""
        return CRISIS_RESPONSE
    
    def get_hotlines(self) -> List[Dict[str, str]]:
        """获取心理援助热线列表"""
        return CRISIS_HOTLINES
    
    def format_hotlines(self) -> str:
        """格式化热线信息"""
        result = "📞 全国心理援助热线：\n\n"
        for hotline in CRISIS_HOTLINES:
            result += f"• {hotline['name']}: {hotline['number']} ({hotline['time']})\n"
        return result
    
    def needs_intervention(self, risk_level: str) -> bool:
        """判断是否需要干预"""
        return risk_level in ["HIGH", "MEDIUM"]
    
    def get_intervention_message(self, risk_level: str) -> str:
        """获取干预消息"""
        if risk_level == "HIGH":
            return self.get_crisis_response()
        elif risk_level == "MEDIUM":
            return "我注意到你可能正在经历一些困难。如果你需要专业帮助，可以随时拨打心理援助热线。\n\n" + self.format_hotlines()
        return ""
