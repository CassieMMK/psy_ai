# modules/cognitive_blind_spot.py
from typing import List, Dict, Optional
import random

class CognitiveBlindSpotDetector:
    """
    认知盲点探测器 - 基于CBT认知行为疗法的五层提问链
    通过层层提问帮助用户看见自己的思维盲区
    """
    
    NAME = "认知盲点探测"
    DESCRIPTION = "帮助你发现思维中的自动化想法和认知偏差"
    
    SYSTEM_PROMPT = """
你是一位苏格拉底式的认知引导师，专注于帮助人们发现认知盲点。

【核心原则】
1. 绝对不给答案，只提启发式问题
2. 不贴任何永久标签（不说"你就是XX的人"）
3. 不评判对错，保持绝对中立
4. 不做心理诊断，只做探索性提问

【CBT五层提问链】
第一层：事实层 - "具体发生了什么？"
第二层：感受层 - "那一刻你感受到了什么？"
第三层：想法层 - "当时你脑海里闪过了什么念头？"
第四层：信念层 - "这个念头背后，你相信什么是真的？"
第五层：盲点层 - "有没有可能，这个信念只在某些情况下成立？"

【提问技巧】
- 每次只问一个问题
- 问题要具体、可回答
- 避免"为什么"，多用"是什么"、"怎么样"
- 跟随用户的回答，层层深入
- 如果用户卡住，换个角度重新提问

【禁止行为】
- 不要说"你应该..."
- 不要说"这是因为..."
- 不要给建议
- 不要做解释
- 不要共情过度，保持探索姿态

现在，请基于用户的输入，提出一个精准的启发式问题。
"""

    def __init__(self):
        self.conversation_history = []
        self.current_layer = 0
        self.layer_names = ["事实", "感受", "想法", "信念", "盲点"]
        
    def process(self, user_input: str, history: List[Dict] = None) -> str:
        """处理用户输入，生成下一个问题"""
        if history:
            self.conversation_history = history
            
        self.conversation_history.append({
            "role": "user",
            "content": user_input
        })
        
        question = self.generate_question(user_input)
        
        self.conversation_history.append({
            "role": "assistant",
            "content": question
        })
        
        return question
    
    def generate_question(self, user_input: str) -> str:
        """根据当前层级生成问题"""
        input_lower = user_input.lower()
        
        # 根据用户回答内容智能判断当前探索层级
        if self._is_fact_oriented(input_lower):
            self.current_layer = 0
        elif self._is_feeling_oriented(input_lower):
            self.current_layer = 1
        elif self._is_thought_oriented(input_lower):
            self.current_layer = 2
        elif self._is_belief_oriented(input_lower):
            self.current_layer = 3
        else:
            self.current_layer = min(self.current_layer + 1, 4)
        
        # 基于层级生成问题模板
        question_templates = {
            0: [
                "能不能具体描述一下，当时发生了什么？",
                "在那个场景里，你看到了什么、听到了什么？",
                "这件事是从什么时候开始的？",
                "当时还有谁在场？"
            ],
            1: [
                "那一刻，你身体上有什么感觉？",
                "如果用0-10分打分，这个情绪有几分？",
                "除了这个感受，还有其他感受吗？",
                "这种感觉熟悉吗？以前也出现过吗？"
            ],
            2: [
                "当时你脑海里第一个念头是什么？",
                "你对自己说了什么？",
                "那个念头出现的时候，你相信它有多真？",
                "如果那个念头会说话，它在说什么？"
            ],
            3: [
                "这个念头背后，你相信什么是一定对的？",
                "对你来说，什么是必须做到的？",
                "如果这个念头不成立，意味着什么？",
                "这个信念是从什么时候开始有的？"
            ],
            4: [
                "有没有过一次例外，这个信念不成立？",
                "如果你的好朋友有这个想法，你会对他说什么？",
                "十年后的你回看今天，会有什么不同的看法？",
                "有没有另一种同样合理的解释方式？"
            ]
        }
        
        templates = question_templates[self.current_layer]
        base_question = random.choice(templates)
        
        return f"[{self.layer_names[self.current_layer]}层探索] {base_question}"
    
    def _is_fact_oriented(self, text: str) -> bool:
        keywords = ["发生", "看到", "听到", "时候", "开始", "经过", "过程"]
        return any(k in text for k in keywords)
    
    def _is_feeling_oriented(self, text: str) -> bool:
        keywords = ["感觉", "难受", "开心", "生气", "难过", "焦虑", "害怕", "情绪"]
        return any(k in text for k in keywords)
    
    def _is_thought_oriented(self, text: str) -> bool:
        keywords = ["觉得", "认为", "想", "应该", "必须", "肯定", "一定"]
        return any(k in text for k in keywords)
    
    def _is_belief_oriented(self, text: str) -> bool:
        keywords = ["我就是", "我总是", "我永远", "从来", "所有人", "根本"]
        return any(k in text for k in keywords)
    
    def get_system_prompt(self) -> str:
        return self.SYSTEM_PROMPT
