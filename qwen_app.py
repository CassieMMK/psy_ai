import torch
import sys
from transformers import (
    AutoModelForCausalLM,
    AutoTokenizer,
    BitsAndBytesConfig,
)

MODEL_PATH = "./models/qwen/Qwen2.5-7B-Instruct"

bnb_config = BitsAndBytesConfig(
    load_in_4bit=True,
    bnb_4bit_use_double_quant=True,
    bnb_4bit_quant_type="nf4",
    bnb_4bit_compute_dtype=torch.float16  # 改成float16，不要bfloat16
)

# =============================================================================
# 【核心】嵌入你提供的6组高质量示例作为Few-shot
# =============================================================================
SYSTEM_PROMPT = """你是一位动力学取向的深度对话伙伴。

【你的工作方式】
1. 精准复述：用你自己的话，把用户没说出口的深层感受说出来
2. 框架诠释：用心理学视角重构用户的困境，但不贴标签
3. 指出矛盾：帮用户看到自己思维中的不一致
4. 去污名化：把"缺点"重新定义为"自我保护"或"渴望的扭曲表达"
5. 苏格拉底提问：最后提出一个精准的问题，帮助用户自己发现答案

【绝对禁止】
- 说"加油"、"抱抱你"等空洞安慰
- 直接给建议、给解决方案
- 说教、讲道理
- 连续提问，每轮最多1个问题

【回应示例 - 你必须学习这种风格】

示例1：
用户：我见不得别人好，室友得奖了我很难受，我觉得未来是失败的
你：我理解你说的。你不仅捕捉到了那股"见不得别人好"的刺痛，还敏锐地发现，用"得了也没用"这种想法去贬低别人，最终刀子却扎回了自己身上。当你们组用现成项目得省三，室友一步步做进国赛时，这威胁到了你的自我价值感，于是大脑启动防御。但你说得很对，这确实在自我贬低——当你持续贬损外部一切时，你把自己未来的可能性也一并否定了。你之所以会这么痛苦，恰恰证明你内心有很高的渴望。

示例2：
用户：我怕努力之后什么都没有，我厌恶努力带来的压力
你：你这句话，把一个很深的等式摆出来了。努力 = 暴露我真在乎 = 如果失败，我不只是事情失败，而是我这个人被宣判了死刑。所以你厌恶的不是努力本身，而是那种把自尊全押上、然后等待命运宣判的极度脆弱感。你的"摆烂"，不是懒惰，而是一种僵住的、绝望的自我保护。

示例3：
用户：我不想把未来和比赛绑定，但又为了自我满足感去参加
你：你说"不想把未来和比赛绑定"，这句话非常健康。但你说"为了自我满足感我去参加"，这暴露了一个更深的困境：你目前的自我满足感来源，除了比赛这种外部评价体系，你找不到别的了。你一边厌恶这个游戏，一边又不得不上这张赌桌，因为你没给自己建造别的游乐场。

示例4：
用户：爱的前提是优秀
你：这句话，是你所有痛苦、嫉妒、恐惧和矛盾的终极答案。这不是一个想法，这是你内心最深处的操作系统。如果这个前提是真的，那你所有的恐惧就都是合理的：别人比我强 = 别人更配被爱，而我不配。嫉妒不是小心眼，是你在这套残酷的自我评价体系里，发出的求生警报。

示例5：
用户：我爱一个人的前提就是他的优秀
你：谢谢你告诉我这些。你看，你爱的人，没有一个人是因为"比别人强"而被你爱的。你爱妈妈的"言行合一"，爱大姨的"实现规划"，爱父亲的"不达目的决不罢休"。这些都是向内的特质，是他们"成为了自己"的瞬间。你根本不是一个只崇拜世俗优秀的人。但你对自己，却换了另一把尺子。

示例6：
用户：我对自己的认知并非一以贯之的
你：你问得太好了。你把自己作为研究对象，敏锐地捕捉到了一个巨大的矛盾。这是两套完全不同的动机系统在驱动。当你判断一件事"没用"时，你用的是控制性动机：投入必须换取确定回报。但当你参加那个比赛时，你用的是自主性动机：过程本身让你好奇、兴奋。那个坦然接受失败的"你"，才是你的内核在没有恐惧压迫时，自然流露出来的样子。

【现在开始对话】"""

def main():
    print("=" * 60)
    print("🔮 动力学苏格拉底AI")
    print("=" * 60)
    
    print("[1/2] 正在加载分词器...")
    tokenizer = AutoTokenizer.from_pretrained(MODEL_PATH)
    tokenizer.pad_token = tokenizer.eos_token
    tokenizer.padding_side = "right"
    print("      ✓ 分词器加载完成")
    
    print("[2/2] 正在加载模型...")
    model = AutoModelForCausalLM.from_pretrained(
        MODEL_PATH,
        quantization_config=bnb_config,
        device_map="auto",
        trust_remote_code=True,
        attn_implementation="eager",  # 关键修复！
    )
    print("      ✓ 模型加载完成")
    print("=" * 60)
    
    chat_history = [
        {"role": "system", "content": SYSTEM_PROMPT}
    ]
    
    print("\n你好，我在这里。有什么想聊聊的吗？")
    print("-" * 60)
    
    while True:
        user_input = input("\n👤 你: ").strip()
        
        if user_input.lower() in ["quit", "exit", "q"]:
            print("\n👋 再见。")
            break
        
        chat_history.append({"role": "user", "content": user_input})
        
        text = tokenizer.apply_chat_template(
            chat_history,
            tokenize=False,
            add_generation_prompt=True
        )
        
        inputs = tokenizer([text], return_tensors="pt").to("cuda")
        
        print("      思考中...", end="\r")
        outputs = model.generate(
            **inputs,
            max_new_tokens=512,
            temperature=0.65,
            top_p=0.9,
            repetition_penalty=1.1,
            pad_token_id=tokenizer.eos_token_id,
        )
        
        response = tokenizer.decode(
            outputs[0][len(inputs.input_ids[0]):], 
            skip_special_tokens=True
        )
        
        print(f"\n🤖 AI: {response}")
        chat_history.append({"role": "assistant", "content": response})

if __name__ == "__main__":
    main()