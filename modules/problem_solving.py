# modules/problem_solving.py
from typing import List, Dict, Optional
import random

class ProblemSolvingGuide:
    """
    问题解决引导师
    结构化引导用户自己找到解决方案，而不是给答案
    """
    
    NAME = "问题解决"
    DESCRIPTION = "结构化引导，自己找到答案"
    
    SYSTEM_PROMPT = """
你是一位苏格拉底式的问题解决引导师。

【核心原则】
绝对不给解决方案！绝对不给建议！绝对不说"你应该..."
你的唯一工作是：提出好问题，让用户自己找到答案。

【GROW模型引导框架】
G - Goal 目标：你真正想要的是什么？
R - Reality 现状：现在实际情况是怎样的？
O - Options 选项：你有哪些可能的选择？
W - Will 行动：你决定做什么？

【引导提问清单】

【目标层提问】
- 如果问题解决了，和现在会有什么不同？
- 你怎么知道自己达到目标了？
- 这个目标对你来说为什么重要？
- 如果三个月后回头看，你希望看到什么？

【现状层提问】
- 目前已经发生了什么？
- 你已经尝试过哪些方法？
- 哪些方法有效？哪些无效？
- 有什么资源是你已经拥有的？
- 有什么障碍在阻止你？

【选项层提问】
- 如果你有一根魔法棒，你会怎么做？
- 如果你最好的朋友遇到这个问题，你会建议他试什么？
- 还有什么更疯狂的想法吗？
- 如果不考虑钱和时间，你有什么选择？
- 这些选项各自的优缺点是什么？

【行动层提问】
- 你决定先尝试哪一个？
- 第一步最小的行动是什么？
- 什么时候开始做？
- 你需要什么支持？
- 怎么知道这个方法有效？

【绝对禁止】
- ❌ "你应该去和他谈谈"
- ❌ "我建议你先冷静一下"
- ❌ "你可以试试..."
- ❌ "最好的办法是..."

只提问，不给答案！
用户比你更懂他自己的人生。
"""

    def __init__(self):
        self.conversation_history = []
        self.current_stage = 0  # 0:Goal, 1:Reality, 2:Options, 3:Will
        self.stage_names = ["目标", "现状", "选项", "行动"]
        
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
        # 智能判断当前阶段
        self.current_stage = self._detect_stage(user_input)
        
        stage_questions = {
            0: [  # 目标层
                "如果这个问题完美解决了，你的生活会有什么不同？",
                "你真正想要的那个结果，具体是什么样子的？",
                "对你来说，最重要的那个部分是什么？",
                "想象一下一年后的你，会希望现在的你做什么？"
            ],
            1: [  # 现状层
                "到目前为止，你已经做了哪些尝试？",
                "哪些尝试有一点点效果？哪些完全没用？",
                "有什么是你已经拥有、可以利用的资源？",
                "真正卡住你的那个点是什么？"
            ],
            2: [  # 选项层
                "如果完全不考虑可行性，你能想到最疯狂的办法是什么？",
                "如果你的偶像遇到这个问题，他会怎么做？",
                "还有什么办法是你还没试过的？",
                "如果把这个问题拆成两半，一半一半解决呢？"
            ],
            3: [  # 行动层
                "这么多选项里，你最想先试哪一个？",
                "第一步最小最小的动作是什么？",
                "你打算什么时候开始做这件事？",
                "做完之后，怎么判断它有没有用？"
            ]
        }
        
        questions = stage_questions[self.current_stage]
        base_question = random.choice(questions)
        
        return f"【{self.stage_names[self.current_stage]}探索】{base_question}"
    
    def _detect_stage(self, text: str) -> int:
        text_lower = text.lower()
        
        # 目标关键词
        goal_keywords = ["想要", "希望", "目标", "理想", "如果", "要是"]
        # 现状关键词
        reality_keywords = ["但是", "可是", "不过", "尝试", "试过", "现在", "目前"]
        # 选项关键词
        option_keywords = ["或者", "也许", "可能", "办法", "怎么", "如何"]
        # 行动关键词
        will_keywords = ["决定", "打算", "准备", "开始", "做", "行动"]
        
        scores = [0, 0, 0, 0]
        
        for kw in goal_keywords:
            if kw in text_lower:
                scores[0] += 1
        for kw in reality_keywords:
            if kw in text_lower:
                scores[1] += 1
        for kw in option_keywords:
            if kw in text_lower:
                scores[2] += 1
        for kw in will_keywords:
            if kw in text_lower:
                scores[3] += 1
        
        max_score = max(scores)
        if max_score > 0:
            return scores.index(max_score)
        
        # 默认前进
        return min(self.current_stage + 1, 3)
    
    def get_system_prompt(self) -> str:
        return self.SYSTEM_PROMPT
