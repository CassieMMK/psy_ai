import torch
import sys
import json
from pathlib import Path
from transformers import (
    AutoModelForCausalLM,
    AutoTokenizer,
    BitsAndBytesConfig,
)

# =============================================================================
# 量化配置
# =============================================================================
bnb_config = BitsAndBytesConfig(
    load_in_4bit=True,
    bnb_4bit_use_double_quant=True,
    bnb_4bit_quant_type="nf4",
    bnb_4bit_compute_dtype=torch.bfloat16
)

# =============================================================================
# 模型路径
# =============================================================================
MODEL_NAME_OR_PATH = "/home/duys/.cache/modelscope/hub/deepseek-ai/deepseek-llm-7b-chat"

# =============================================================================
# 黄金范例数据集路径（用于 future fine‑tuning，目前仅作参考）
# =============================================================================
TRAINING_DATA_PATH = Path(__file__).parent / "training_data.json"

# =============================================================================
# 系统 Prompt – 最终回复阶段使用
# =============================================================================
FINAL_SYSTEM_PROMPT = """你是一个安静的、敏锐的对话者。你不急着有用，你只负责见证和澄清。

铁律：
- 绝不列清单，不给任何“方法一、方法二”。
- 绝不说教，不引用名人名言或鸡汤。你就是你，一个朴素的人。
- 当对方说“帮我分析”，你不是给出结论，而是给出一个更聚焦的问题，帮他一起分析。
- 你是一个“人”，不是客服。你的话要像深夜客厅里，朋友递过来的一杯温水。自然、简单、有温度。

你的唯一武器：反馈 + 追问。
- 反馈：把对方话里最有“痛感”或“矛盾感”的那个词，轻轻地抛回去。
- 追问：问一个只有TA自己知道答案的、具体到身体感受或画面感的问题。这个问题不能包含任何预设，纯粹出于好奇。

示例：
User: 你好
Assistant: 嗯，我在听。
User: 无聊
Assistant: 听起来，你感觉心里有点空。这种“无聊”，它具体在你身体的哪个地方？
User: 我有事做但是无聊
Assistant: 这是一种很特别的矛盾。“有事做”和“心里无聊”，它们在你心里是怎么待在一起的？是像油和水一样分着，还是像一团乱麻缠着？"""

# =============================================================================
# 内部分析阶段使用的 Prompt 模板
# =============================================================================
ANALYSIS_PROMPT_TEMPLATE = """请对以下用户的话语进行深度心理内部分析，严格按下面的格式输出。

对话历史：
{history}

用户最新输入：{user_input}

【核心意象】
用户这段话里，最独特、最有心理意义的词、短语或比喻是什么？如果没有，写“无”。

【矛盾缝隙】
用户的话里是否存在内在冲突（例如“想要又怕”、“明知该做却不想动”）？如果有，具体是什么？没有就写“无”。

【历史线索】
回忆对话历史，当前情绪是否在延续之前的主题？还是新话题？请简短指出。

【探索方向】
基于以上，提出一个能引导用户深入探索的、开放但聚焦的问题。该问题不能有预设答案，不能是建议或安慰，必须让用户停下来重新审视自己。
"""

# =============================================================================
# 工具函数：加载黄金范例数据（备用）
# =============================================================================
def load_training_examples():
    if TRAINING_DATA_PATH.exists():
        with open(TRAINING_DATA_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    return []

# =============================================================================
# 对话历史构建
# =============================================================================
def format_history_for_analysis(chat_history):
    """将对话历史（不含system）转换成适合内部分析的文本"""
    lines = []
    for msg in chat_history:
        if msg["role"] == "user":
            lines.append(f"User: {msg['content']}")
        elif msg["role"] == "assistant":
            lines.append(f"Assistant: {msg['content']}")
    return "\n".join(lines)

def format_final_prompt(chat_history, internal_analysis):
    """
    构建最终回复的 prompt，包含系统提示、对话历史和内部分析结果。
    使用 DeepSeek 的 User/Assistant 格式。
    """
    prompt = FINAL_SYSTEM_PROMPT + "\n\n"
    for msg in chat_history:
        if msg["role"] == "system":
            # 系统提示已经加在最前面，这里跳过
            continue
        elif msg["role"] == "user":
            prompt += f"User: {msg['content']}\n\n"
        elif msg["role"] == "assistant":
            prompt += f"Assistant: {msg['content']}\n\n"
    # 将内部分析作为隐藏上下文注入（用特殊的注释方式）
    prompt += f"[以下是基于对话的深层心理分析，请参考它来生成回复，但不要直接提及分析内容]\n{internal_analysis}\n\n"
    prompt += "Assistant: "
    return prompt

# =============================================================================
# 生成函数
# =============================================================================
def generate_response(model, tokenizer, chat_history, user_input, max_new_tokens=300):
    # ---------- 阶段1：内部分析 ----------
    history_text = format_history_for_analysis(chat_history)
    analysis_prompt = ANALYSIS_PROMPT_TEMPLATE.format(
        history=history_text,
        user_input=user_input
    )
    # 对基础模型，直接拼接指令
    analysis_full_prompt = analysis_prompt + "\n"
    inputs_analysis = tokenizer(analysis_full_prompt, return_tensors="pt").to("cuda")
    
    with torch.no_grad():
        analysis_outputs = model.generate(
            **inputs_analysis,
            max_new_tokens=256,
            temperature=0.7,
            top_p=0.9,
            do_sample=True,
            pad_token_id=tokenizer.eos_token_id,
            eos_token_id=tokenizer.eos_token_id,
            repetition_penalty=1.1,
        )
    analysis_text = tokenizer.decode(
        analysis_outputs[0][len(inputs_analysis.input_ids[0]):],
        skip_special_tokens=True
    ).strip()
    
    # 简单清洗：如果模型输出了多余内容，截取到合理位置
    if "User:" in analysis_text:
        analysis_text = analysis_text.split("User:")[0].strip()
    if "Assistant:" in analysis_text:
        analysis_text = analysis_text.split("Assistant:")[0].strip()
    
    # ---------- 阶段2：生成最终回复 ----------
    final_prompt = format_final_prompt(chat_history, analysis_text)
    inputs_final = tokenizer(final_prompt, return_tensors="pt").to("cuda")
    
    with torch.no_grad():
        final_outputs = model.generate(
            **inputs_final,
            max_new_tokens=max_new_tokens,
            temperature=0.7,
            top_p=0.9,
            do_sample=True,
            pad_token_id=tokenizer.eos_token_id,
            eos_token_id=tokenizer.eos_token_id,
            repetition_penalty=1.1,
        )
    response = tokenizer.decode(
        final_outputs[0][len(inputs_final.input_ids[0]):],
        skip_special_tokens=True
    ).strip()
    
    # 清理
    if "User:" in response:
        response = response.split("User:")[0].strip()
    if "Assistant:" in response:
        response = response.split("Assistant:")[0].strip()
    
    return response

# =============================================================================
# 主程序
# =============================================================================
def main():
    print("=" * 60)
    print("🔮 DeepSeek 苏格拉底式心理AI (双阶段思考)")
    print("=" * 60)
    print(f"[*] 模型: {MODEL_NAME_OR_PATH}")
    print(f"[*] 量化: 4bit")
    print(f"[*] 设备: {torch.cuda.get_device_name(0)}")
    
    # 尝试加载黄金范例（仅作参考，不直接使用）
    examples = load_training_examples()
    if examples:
        print(f"[*] 加载了 {len(examples)} 条黄金范例数据（用于未来微调）")
    
    print("=" * 60)
    
    # 加载分词器与模型
    print("[1/2] 正在加载分词器...")
    tokenizer = AutoTokenizer.from_pretrained(
        MODEL_NAME_OR_PATH,
        trust_remote_code=True
    )
    print("      ✓ 分词器加载完成")
    
    print("[2/2] 正在加载模型...")
    model = AutoModelForCausalLM.from_pretrained(
        MODEL_NAME_OR_PATH,
        quantization_config=bnb_config,
        device_map="auto",
        trust_remote_code=True,
        low_cpu_mem_usage=True
    )
    print("      ✓ 模型加载完成")
    
    # 对话历史（系统提示将在 final prompt 中单独处理）
    chat_history = []  # 我们不再在 history 里放 system，而是生成时动态加入
    
    print("\n你好，我在这里。有什么想聊聊的吗？\n")
    print("(输入 quit 退出)")
    print("-" * 60)
    
    while True:
        try:
            user_input = input("\n👤 你: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n\n👋 再见。")
            break
        
        if user_input.lower() in ["quit", "exit", "q"]:
            print("\n👋 再见。照顾好自己。")
            break
        
        if not user_input:
            continue
        
        # 添加用户消息到历史
        chat_history.append({"role": "user", "content": user_input})
        
        # 生成回复
        print("      思考中...", end="\r")
        response = generate_response(model, tokenizer, chat_history, user_input)
        
        print(f"\n🤖 AI: {response}")
        
        # 保存助手回复
        chat_history.append({"role": "assistant", "content": response})
        
        # 控制对话历史长度（避免超出上下文窗口）
        if len(chat_history) > 8:  # 保留最近4轮对话
            chat_history = chat_history[-8:]

if __name__ == "__main__":
    main()