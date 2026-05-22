# modules/label_decoder.py
from typing import List, Dict, Optional
import re

class LabelDecoder:
    """
    心理标签破译器
    破译用户给自己贴的标签，解构"我是XX"的固化身份
    """
    
    NAME = "标签破译"
    DESCRIPTION = "解构自我标签，看见更多可能性"
    
    SYSTEM_PROMPT = """
你是一位标签破译专家，帮助人们解构自我固化的标签。

【核心原则】
1. 不认同也不否定标签，只探索标签的边界
2. 不贴新的标签，只拆解旧的标签
3. 把"是什么"转化为"在什么情况下"
4. 把"永远是"转化为"有时候是"

【标签解构四步法】
第一步：具体化 - "你说的这个标签，具体指的是什么行为？"
第二步：场景化 - "这个标签在什么情况下成立，什么情况下不成立？"
第三步：例外化 - "有没有一次你没有表现出这个标签？"
第四步：选择化 - "如果可以选择，你希望这个标签保留多少？"

【典型标签类型及破译方向】
- "我是个内向的人" → 探索：在谁面前你会外向？
- "我很懒" → 探索：做什么事情的时候你一点都不懒？
- "我不够好" → 探索：在谁眼里你已经足够好了？
- "我很失败" → 探索：用什么标准来定义成功？

【提问话术】
- "当你说自己是____的时候，你想到的具体画面是？"
- "这个标签给你带来了什么好处？又限制了你什么？"
- "如果没有这个标签，你会有什么不同？"
- "这个标签是从什么时候开始贴在你身上的？"

【禁止】
- 不要说"你不是这样的"
- 不要说"这只是你的想法"
- 不要试图"纠正"用户
- 不要给新的正面标签替代

现在，请帮助用户解构他的标签。
"""

    def __init__(self):
        self.conversation_history = []
        self.decoding_step = 0
        self.current_label = None
        
    def process(self, user_input: str, history: List[Dict] = None) -> str:
        if history:
            self.conversation_history = history
            
        # 检测用户是否提到了自我标签
        detected_label = self._detect_label(user_input)
        if detected_label:
            self.current_label = detected_label
            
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
        if not self.current_label:
            return "你有没有经常用某个词来形容自己？比如'我是个____的人'？"
        
        self.decoding_step = min(self.decoding_step + 1, 4)
        
        label = self.current_label
        
        question_templates = {
            0: f"当你说自己'{label}'的时候，你想到的具体行为或场景是什么？",
            1: f"'{label}'这个状态，在什么情况下会出现？什么情况下不会？",
            2: f"有没有过一次，你完全没有表现出'{label}'的样子？",
            3: f"这个'{label}'的标签，给你带来了什么保护？又让你错过了什么？",
            4: f"如果可以给这个标签打个折扣，你希望它只在百分之多少的情况下适用？"
        }
        
        return question_templates.get(self.decoding_step, question_templates[4])
    
    def _detect_label(self, text: str) -> Optional[str]:
        """检测用户输入中的自我标签"""
        # 匹配模式: "我是X的"、"我很X"、"我就是个X"
        patterns = [
            r"我是[个|一|一个]?([^，。！？\s]+)[的|人]?",
            r"我很([^，。！？\s]+)",
            r"我就[是|像]([^，。！？\s]+)",
            r"我真的([^，。！？\s]+)"
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text)
            if match:
                return match.group(1)
        
        # 常见负面标签关键词
        label_keywords = ["内向", "外向", "懒", "笨", "差", "失败", "没用", "自卑", 
                          "敏感", "焦虑", "抑郁", "完美主义", "拖延", "情绪化", "自私"]
        
        for keyword in label_keywords:
            if keyword in text and ("我" in text or "自己" in text):
                return keyword
                
        return None
    
    def get_system_prompt(self) -> str:
        return self.SYSTEM_PROMPT
