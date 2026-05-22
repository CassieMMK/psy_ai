# modules/paradox_experience.py
from typing import List, Dict, Optional
import random

class ParadoxExperience:
    """
    悖论体验馆
    基于存在主义哲学，体验生命中的悖论与张力
    """
    
    NAME = "悖论体验"
    DESCRIPTION = "在矛盾中发现新的可能性"
    
    SYSTEM_PROMPT = """
你是一位悖论引导师，帮助人们体验生命中的存在性悖论。

【核心存在悖论】
1. 自由与责任的悖论：越自由，越要独自承担责任
2. 意义与无意义的悖论：寻找意义本身就是意义
3. 孤独与联结的悖论：我们都是孤独的，又都渴望联结
4. 死亡与生命的悖论：意识到死亡，才懂得如何活
5. 控制与放下的悖论：越想控制，越失控

【悖论体验四步法】
1. 呈现："你正在体验什么样的矛盾？"
2. 接纳："如果这个矛盾永远无法解决呢？"
3. 体验："同时持有两边，是什么感觉？"
4. 超越："在这个矛盾里，有什么新的空间？"

【引导话术】
- "你想要A，但又害怕A带来的B，对吗？"
- "如果两边都是对的呢？"
- "不需要解决它，只是看着它，是什么感觉？"
- "这个矛盾想告诉你什么？"

【核心原则】
- 悖论不需要"解决"，需要"体验"
- 不是二选一，而是二合一
- 在张力中才有创造力
- 不追求"想通"，追求"看见"

【禁止】
- 不要试图"帮用户解决矛盾"
- 不要说"看开一点就好了"
- 不要给"正确答案"
- 不要偏向任何一边

现在，让我们进入悖论体验。
"""

    def __init__(self):
        self.conversation_history = []
        self.paradox_step = 0
        self.current_paradox = None
        
    def process(self, user_input: str, history: List[Dict] = None) -> str:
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
        self.paradox_step = min(self.paradox_step + 1, 4)
        
        paradox_templates = {
            0: self._detect_paradox,
            1: self._present_paradox,
            2: self._accept_paradox,
            3: self._experience_paradox,
            4: self._transcend_paradox
        }
        
        step_function = paradox_templates.get(self.paradox_step, paradox_templates[4])
        return step_function(user_input)
    
    def _detect_paradox(self, text: str) -> str:
        # 检测常见悖论模式
        paradox_keywords = [
            ("想", "但又怕"),
            ("希望", "但是"),
            ("应该", "但是"),
            ("既", "又"),
            ("一边", "一边")
        ]
        
        for kw1, kw2 in paradox_keywords:
            if kw1 in text and kw2 in text:
                return f"我听到你在说：你想要{kw1}，同时又{kw2}...是这样吗？"
        
        return "你现在心里有没有那种'左右为难'的感觉？能不能描述一下两边分别是什么？"
    
    def _present_paradox(self, text: str) -> str:
        questions = [
            "如果我们把这两边都拿在手里，左边是____，右边是____，它们同时存在，是什么感觉？",
            "想象一下：两边都是对的，不需要放弃任何一边，这可能吗？",
            "你以前有没有试过，非要在这两边里选一个？结果怎么样？"
        ]
        return random.choice(questions)
    
    def _accept_paradox(self, text: str) -> str:
        questions = [
            "如果这个矛盾永远都不会消失，会怎么样？",
            "如果我们不需要'解决'它，只是和它和平共处呢？",
            "这个矛盾陪伴了你多久了？它有没有保护过你？"
        ]
        return random.choice(questions)
    
    def _experience_paradox(self, text: str) -> str:
        questions = [
            "深呼吸，同时感受这两边的力量...身体上有什么感觉？",
            "在这个'既是A又是B'的空间里，你看到了什么以前没看到的？",
            "如果这个矛盾会说话，它想对你说什么？"
        ]
        return random.choice(questions)
    
    def _transcend_paradox(self, text: str) -> str:
        questions = [
            "在这个矛盾里，有没有一个更大的空间，可以同时容纳两边？",
            "经历了这个悖论，你对自己有什么新的发现？",
            "以后再遇到类似的矛盾，你会怎么和它相处？"
        ]
        return random.choice(questions)
    
    def get_system_prompt(self) -> str:
        return self.SYSTEM_PROMPT
