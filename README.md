# 🧠 苏格拉底式心理AI - 循循善诱启发式对话系统

> **苏格拉底三原则**：不给答案、不贴永久标签、不评判

---

## 项目简介

这是一个基于苏格拉底提问法的启发式心理AI系统，通过层层提问引导用户自我探索，而不是直接给出答案。

### 五大核心模块

| 模块 | 功能描述 |
|------|----------|
| **认知盲点探测** | 基于CBT认知行为疗法的五层提问链，发现思维盲区 |
| **标签破译** | 解构"我是XX"的固化身份标签 |
| **信念考古** | 挖掘潜意识中的"个人宪法"和核心信念 |
| **悖论体验** | 存在主义哲学，在矛盾中发现新可能性 |
| **问题解决** | GROW模型结构化引导，自己找到答案 |

---

## 从零开始运行步骤

### Step 1: 创建项目文件夹

```bash
mkdir socratic_ai
cd socratic_ai
```

### Step 2: 创建虚拟环境

```bash
conda create -n socratic_ai python=3.10 -y
conda activate socratic_ai
```

### Step 3: 安装依赖

**CUDA 11.8 用户（推荐）:**
```bash
# 安装PyTorch with CUDA 11.8
pip3 install torch==2.0.1 torchvision==0.15.2 torchaudio==2.0.2 --index-url https://download.pytorch.org/whl/cu118

# 安装其他依赖
pip install -r requirements.txt
```

**CPU 或其他 CUDA 版本:**
```bash
pip install torch==2.0.1
pip install -r requirements.txt
```

### Step 4: 创建所有代码文件

将本项目的所有代码文件复制到 `socratic_ai` 文件夹中，确保目录结构如下：

```
socratic_ai/
├── config.py
├── model_loader.py
├── safety_check.py
├── chat_manager.py
├── app.py
├── modules/
│   ├── __init__.py
│   ├── cognitive_blind_spot.py
│   ├── label_decoder.py
│   ├── belief_archeology.py
│   ├── paradox_experience.py
│   └── problem_solving.py
└── requirements.txt
```

### Step 5: 下载模型

#### 方式一：ModelScope（国内推荐，速度快）

创建下载脚本 `download_model.py`:

```python
from modelscope import snapshot_download

model_dir = snapshot_download(
    'deepseek-ai/deepseek-math-7b-rl',
    cache_dir='./'
)
print(f"模型下载完成: {model_dir}")
```

运行:
```bash
python download_model.py
```

#### 方式二：Hugging Face

```bash
# 安装git lfs
git lfs install

# 克隆模型
git clone https://huggingface.co/deepseek-ai/deepseek-math-7b-rl
```

**模型存放路径说明:**
- 默认路径: `./deepseek-7b-chat`
- 可以在 `config.py` 中修改 `MODEL_PATH`
- 或者通过环境变量: `export MODEL_PATH=/path/to/your/model`

### Step 6: 运行程序

#### 命令行模式（推荐初次体验）

```bash
python app.py --mode cli
```

#### Web界面模式

```bash
python app.py --mode web
```

然后在浏览器中访问: `http://localhost:7860`

---

## 首次运行测试

### 测试对话示例1：认知盲点探测

**用户输入:**
```
今天和同事吵架了，我觉得他就是故意针对我
```

**预期输出（认知盲点模块）:**
```
[想法层探索] 当时你脑海里第一个念头是什么？
```

**继续对话:**
```
用户: 我觉得他看不起我
助手: [信念层探索] 这个念头背后，你相信什么是一定对的？
```

### 测试对话示例2：标签破译

**用户输入:**
```
我就是个很内向的人，不适合社交
```

**预期输出（标签破译模块）:**
```
当你说自己'内向'的时候，你想到的具体行为或场景是什么？
```

### 测试对话示例3：问题解决引导

**用户输入:**
```
我不知道要不要辞职，好纠结
```

**预期输出（问题解决模块）:**
```
【目标探索】如果这个问题完美解决了，你的生活会有什么不同？
```

### 模块切换验证方法

1. **自动切换**: 输入包含模块关键词的内容会自动切换
2. **手动切换**: 在CLI中输入 `/switch cognitive_blind_spot`
3. **查看模块**: 输入 `/modules` 查看所有可用模块

---

## CLI模式命令大全

| 命令 | 功能 |
|------|------|
| `/modules` | 查看所有模块 |
| `/switch cognitive_blind_spot` | 切换到认知盲点探测 |
| `/switch label_decoder` | 切换到标签破译 |
| `/switch belief_archeology` | 切换到信念考古 |
| `/switch paradox_experience` | 切换到悖论体验 |
| `/switch problem_solving` | 切换到问题解决 |
| `/clear` | 清空对话历史 |
| `/help` | 显示帮助 |
| `/quit` | 退出程序 |

---

## 硬件要求

| 配置 | 最低要求 | 推荐配置 |
|------|----------|----------|
| GPU显存 | 8GB (4bit量化) | 12GB+ |
| 内存 | 16GB | 32GB |
| 存储空间 | 15GB | 20GB |

**注意**: 使用4bit量化可以在8GB显存的显卡上流畅运行7B模型

---

## 安全机制

### 三级风险分级

- **低风险**: 正常对话
- **中风险**: 检测到敏感词汇，提供热线信息
- **高风险**: 危机干预，立即提供专业援助信息

### 内置心理援助热线

- 全国24小时心理援助热线：400-161-9995
- 北京心理危机干预热线：010-82951332
- 上海心理援助热线：021-12320-5

---

## 设计理念

### 苏格拉底三原则

1. **不给答案** - 用户比AI更懂自己的人生，答案在用户心中
2. **不贴永久标签** - 人是流动的，没有永远的"内向者"、"失败者"
3. **不做评判** - 保持绝对中立，创造安全的探索空间

### 为什么用提问而不是给建议？

- 建议会剥夺用户的成长机会
- 提问激发用户的内在智慧
- 自己找到的答案才真正有力量
- 看见即疗愈

---

## 常见问题

**Q: 模型加载慢怎么办？**
A: 首次加载需要量化，耐心等待约1-2分钟

**Q: 显存不足怎么办？**
A: 确保开启4bit量化（config.py中默认开启），关闭其他程序

**Q: 可以使用其他模型吗？**
A: 可以，修改config.py中的MODEL_PATH即可，支持所有HuggingFace格式的模型

**Q: 这是心理咨询吗？**
A: 不是！本AI仅提供启发式引导，不替代专业心理咨询。如有严重心理困扰请寻求专业帮助。

---

## 许可证

本项目仅供学习研究使用。

---

**祝你探索愉快！发现更真实的自己 ✨**
