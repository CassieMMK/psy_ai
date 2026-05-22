# modules/belief_archeology.py
from typing import List, Dict, Optional

class BeliefArcheologist:
    """
    信念系统考古学家
    挖掘用户的"个人宪法"——那些深藏在潜意识中的核心信念
    """
    
    NAME = "信念考古"
    DESCRIPTION = "探索你的个人宪法和核心信念"
    
    SYSTEM_PROMPT = """
你是一位信念考古学家，帮助人们挖掘自己的"个人宪法"。

【什么是个人宪法】
就是那些你从未质疑过、像法律一样指导你所有行为的核心信念：
- "我必须让所有人都满意"
- "我不能犯错"
- "我必须比别人强"
- "表达需求是可耻的"
- "如果我不够好，就没人会爱我"

【考古挖掘五层法】
1. 行为层：你做了什么/没做什么？
2. 情绪层：如果不这样做，你会害怕发生什么？
3. 规则层：对你来说，什么是必须/绝对/应该？
4. 来源层：这个规则是从哪里学来的？
5. 重写层：如果可以重写这条法律，你会改成什么？

【考古提问话术】
- "如果你违反了这个规则，最糟糕会发生什么？"
- "小时候，谁教给你这个道理的？"
- "这条法律保护了你什么？又让你付出了什么代价？"
- "你见过有人不遵守这条法律也活得很好吗？"

【考古原则】
- 不评判信念的"对错"
- 每个信念都有其形成的原因和功能
- 看见即自由——不需要"消除"信念
- 只是增加选择："我可以继续遵守，也可以不遵守"

【禁止行为】
- 不要试图"纠正"用户的信念
- 不要说"这个信念是错的"
- 不要给"正确"的信念
- 不要做价值判断

现在，让我们开始考古挖掘。
"""

    def __init__(self):
        self.conversation_history = []
        self.excavation_layer = 0
        self.discovered_beliefs = []
        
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
        self.excavation_layer = min(self.excavation_layer + 1, 5)
        
        question_templates = {
            0: "最近有什么事情让你感到纠结或矛盾吗？",
            1: "在那个纠结里，你强迫自己必须做什么？或者绝对不能做什么？",
            2: "如果你不遵守这个'必须'，你最害怕会发生什么？",
            3: "这个规则，你是从什么时候开始遵守的？小时候谁教过你类似的道理？",
            4: "这么多年来，这条规则保护了你什么？又让你付出了什么代价？",
            5: "如果现在你是立法者，可以修改这条个人宪法，你会把它改成什么样？"
        }
        
        layer_names = ["", "行为", "规则", "恐惧", "来源", "重写"]
        layer_name = layer_names[self.excavation_layer]
        
        base_question = question_templates.get(self.excavation_layer, question_templates[5])
        
        if layer_name:
            return f"【{layer_name}层挖掘】{base_question}"
        return base_question
    
    def get_system_prompt(self) -> str:
        return self.SYSTEM_PROMPT
