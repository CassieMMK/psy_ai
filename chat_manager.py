# chat_manager.py
from typing import List, Dict, Optional, Tuple
from collections import defaultdict

from config import (
    MAX_HISTORY_LENGTH,
    SYSTEM_PROMPT_TEMPLATE,
    MODULE_KEYWORDS,
    MODULE_NAMES,
    MODULE_DESCRIPTIONS
)
from modules import (
    CognitiveBlindSpotDetector,
    LabelDecoder,
    BeliefArcheologist,
    ParadoxExperience,
    ProblemSolvingGuide
)

class ChatManager:
    """
    对话管理器
    对话历史管理、模块自动识别与切换、状态机流转
    """
    
    def __init__(self):
        self.conversation_history: List[Dict] = []
        self.current_module = None
        self.module_instances = {
            "cognitive_blind_spot": CognitiveBlindSpotDetector(),
            "label_decoder": LabelDecoder(),
            "belief_archeology": BeliefArcheologist(),
            "paradox_experience": ParadoxExperience(),
            "problem_solving": ProblemSolvingGuide()
        }
        self.module_scores = defaultdict(int)
        self.system_prompt = SYSTEM_PROMPT_TEMPLATE
        
    def add_message(self, role: str, content: str) -> None:
        """添加消息到历史"""
        self.conversation_history.append({
            "role": role,
            "content": content
        })
        
        # 限制历史长度
        if len(self.conversation_history) > MAX_HISTORY_LENGTH:
            self.conversation_history = self.conversation_history[-MAX_HISTORY_LENGTH:]
    
    def detect_module(self, user_input: str) -> str:
        """根据用户输入自动识别最合适的模块"""
        input_lower = user_input.lower()
        
        # 重置分数
        self.module_scores.clear()
        
        # 关键词匹配计分
        for module_name, keywords in MODULE_KEYWORDS.items():
            for keyword in keywords:
                if keyword in input_lower:
                    self.module_scores[module_name] += 1
        
        # 如果有匹配的模块，选择分数最高的
        if self.module_scores:
            best_module = max(self.module_scores.items(), key=lambda x: x[1])
            if best_module[1] > 0:
                return best_module[0]
        
        # 如果没有匹配，默认使用问题解决
        return "problem_solving"
    
    def switch_module(self, module_name: str) -> str:
        """切换到指定模块"""
        if module_name in self.module_instances:
            self.current_module = module_name
            return f"已切换到【{MODULE_NAMES[module_name]}】模块\n{MODULE_DESCRIPTIONS[module_name]}"
        return f"未找到模块: {module_name}"
    
    def get_current_module_instance(self):
        """获取当前模块实例"""
        if self.current_module and self.current_module in self.module_instances:
            return self.module_instances[self.current_module]
        return None
    
    def process_input(self, user_input: str) -> Tuple[str, str]:
        """
        处理用户输入
        返回: (模块响应, 当前模块名)
        """
        # 添加用户消息
        self.add_message("user", user_input)
        
        # 自动检测模块（如果还没有选择）
        if not self.current_module:
            self.current_module = self.detect_module(user_input)
        
        # 获取当前模块并处理
        module_instance = self.get_current_module_instance()
        if module_instance:
            response = module_instance.process(user_input, self.conversation_history)
        else:
            response = "请选择一个模块开始探索。"
        
        # 添加助手回复
        self.add_message("assistant", response)
        
        return response, self.current_module
    
    def get_available_modules(self) -> List[Dict[str, str]]:
        """获取可用模块列表"""
        return [
            {
                "id": module_id,
                "name": MODULE_NAMES[module_id],
                "description": MODULE_DESCRIPTIONS[module_id]
            }
            for module_id in self.module_instances.keys()
        ]
    
    def clear_history(self) -> None:
        """清空对话历史"""
        self.conversation_history.clear()
        self.current_module = None
        # 重置所有模块状态
        for instance in self.module_instances.values():
            instance.conversation_history = []
    
    def get_system_prompt(self) -> str:
        """获取系统提示词"""
        if self.current_module:
            module_instance = self.get_current_module_instance()
            if module_instance:
                return module_instance.get_system_prompt()
        return self.system_prompt
