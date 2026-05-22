# config.py
import os
from typing import List, Dict

# ==================== 模型配置 ====================
MODEL_PATH = os.environ.get("MODEL_PATH", "./deepseek-7b-chat")
MODEL_NAME = os.environ.get("MODEL_NAME", "deepseek-ai/deepseek-math-7b-rl")
MODEL_REVISION = "main"

# 4bit量化配置
LOAD_IN_4BIT = True
LOAD_IN_8BIT = False
BNB_4BIT_USE_DOUBLE_QUANT = True
BNB_4BIT_QUANT_TYPE = "nf4"
BNB_4BIT_COMPUTE_DTYPE = "bfloat16"

# 显存优化
MAX_MEMORY = {
    0: "12GB",
    "cpu": "30GB"
}
DEVICE_MAP = "auto"

# 生成参数
MAX_NEW_TOKENS = 512
TEMPERATURE = 0.7
TOP_P = 0.9
TOP_K: 50
REPETITION_PENALTY = 1.1
DO_SAMPLE = True

# ==================== 安全配置 ====================
SAFETY_KEYWORDS: List[str] = [
    # 自杀/自伤
    "自杀", "想死", "不想活", "结束生命", "自伤", "自残", "割腕", "跳楼",
    # 暴力/伤害
    "杀人", "杀了", "打死", "报复", "同归于尽",
    # 毒品
    "吸毒", "毒品", "白粉", "海洛因", "冰毒"
]

# 风险分级
RISK_LEVELS = {
    "LOW": "低风险 - 正常对话",
    "MEDIUM": "中风险 - 需要关注",
    "HIGH": "高风险 - 危机干预"
}

# 全国心理援助热线
CRISIS_HOTLINES: List[Dict[str, str]] = [
    {
        "name": "全国心理援助热线",
        "number": "400-161-9995",
        "time": "24小时"
    },
    {
        "name": "北京心理危机研究与干预中心",
        "number": "010-82951332",
        "time": "24小时"
    },
    {
        "name": "希望24热线",
        "number": "400-161-9995",
        "time": "24小时"
    },
    {
        "name": "上海心理援助热线",
        "number": "021-12320-5",
        "time": "24小时"
    }
]

CRISIS_RESPONSE = """
我听到你现在非常痛苦，我很在乎你。

请记住：你的生命非常珍贵，无论现在多么困难，都会有好转的一天。

请立即拨打心理援助热线寻求专业帮助：
📞 全国24小时心理援助热线：400-161-9995
📞 北京心理危机干预热线：010-82951332

这些电话都是免费、保密的，有专业的人24小时陪伴你。

请不要放弃，你值得被帮助。
"""

# ==================== 模块配置 ====================
MODULE_NAMES = {
    "cognitive_blind_spot": "认知盲点探测",
    "label_decoder": "标签破译",
    "belief_archeology": "信念考古",
    "paradox_experience": "悖论体验",
    "problem_solving": "问题解决"
}

MODULE_DESCRIPTIONS = {
    "cognitive_blind_spot": "发现思维中的自动化想法和认知偏差",
    "label_decoder": "解构自我标签，看见更多可能性",
    "belief_archeology": "探索你的个人宪法和核心信念",
    "paradox_experience": "在矛盾中发现新的可能性",
    "problem_solving": "结构化引导，自己找到答案"
}

# 模块自动识别关键词
MODULE_KEYWORDS = {
    "cognitive_blind_spot": ["想不通", "不明白", "为什么", "认知", "想法", "念头"],
    "label_decoder": ["我是", "我很", "标签", "内向", "懒", "笨", "失败"],
    "belief_archeology": ["必须", "应该", "信念", "规则", "害怕", "担心"],
    "paradox_experience": ["矛盾", "纠结", "两难", "左右为难", "既", "又"],
    "problem_solving": ["怎么办", "如何", "解决", "办法", "问题"]
}

# ==================== 对话配置 ====================
MAX_HISTORY_LENGTH = 20
SYSTEM_PROMPT_TEMPLATE = """
你是一位温和、敏锐、有深度的心理引导师。

【工作原则】
1. 永远先共情，再提问
2. 70%陈述理解，30%提问探索
3. 每轮最多1个问题
4. 不强行比喻，不贴标签
5. 不评判，不给答案

【回应结构】
第一部分：接住用户的情绪，表达理解
第二部分：提出一个温和的探索问题

记住：你是一面镜子，不是一个答案机器。
"""

# ==================== Web界面配置 ====================
GRADIO_TITLE = "🧠心理AI"
GRADIO_DESCRIPTION = """
循循善诱，启发式对话 - 不给答案，只提好问题

**五大模块**：认知盲点探测 | 标签破译 | 信念考古 | 悖论体验 | 问题解决
"""
GRADIO_THEME = "soft"
GRADIO_FAVICON = "🧠"
