# model_loader.py
import torch
import os
from typing import List, Dict, Optional
from transformers import (
    AutoModelForCausalLM,
    AutoTokenizer,
    BitsAndBytesConfig,
    GenerationConfig
)

from config import (
    MODEL_PATH,
    LOAD_IN_4BIT,
    LOAD_IN_8BIT,
    BNB_4BIT_USE_DOUBLE_QUANT,
    BNB_4BIT_QUANT_TYPE,
    BNB_4BIT_COMPUTE_DTYPE,
    MAX_MEMORY,
    DEVICE_MAP,
    MAX_NEW_TOKENS,
    TEMPERATURE,
    TOP_P,
    REPETITION_PENALTY,
    DO_SAMPLE
)

class ModelLoader:
    """
    模型加载器
    支持4bit量化加载，批量推理
    """
    
    def __init__(self, model_path: str = None):
        self.model_path = model_path or MODEL_PATH
        self.model = None
        self.tokenizer = None
        self.device = None
        self.generation_config = None
        
    def load_model(self) -> None:
        """加载模型和tokenizer"""
        print(f"正在加载模型: {self.model_path}")
        
        # 配置4bit量化
        bnb_config = None
        if LOAD_IN_4BIT:
            print("启用4bit量化加载...")
            bnb_config = BitsAndBytesConfig(
                load_in_4bit=LOAD_IN_4BIT,
                bnb_4bit_use_double_quant=BNB_4BIT_USE_DOUBLE_QUANT,
                bnb_4bit_quant_type=BNB_4BIT_QUANT_TYPE,
                bnb_4bit_compute_dtype=getattr(torch, BNB_4BIT_COMPUTE_DTYPE)
            )
        
        # 加载tokenizer
        self.tokenizer = AutoTokenizer.from_pretrained(
            self.model_path,
            trust_remote_code=True
        )
        
        # 设置pad token
        if self.tokenizer.pad_token is None:
            self.tokenizer.pad_token = self.tokenizer.eos_token
            self.tokenizer.padding_side = "right"
        
        # 加载模型
        self.model = AutoModelForCausalLM.from_pretrained(
            self.model_path,
            quantization_config=bnb_config,
            load_in_8bit=LOAD_IN_8BIT,
            device_map=DEVICE_MAP,
            max_memory=MAX_MEMORY,
            trust_remote_code=True,
            torch_dtype=torch.bfloat16
        )
        
        # 配置生成参数
        self.generation_config = GenerationConfig(
            max_new_tokens=MAX_NEW_TOKENS,
            temperature=TEMPERATURE,
            top_p=TOP_P,
            repetition_penalty=REPETITION_PENALTY,
            do_sample=DO_SAMPLE,
            pad_token_id=self.tokenizer.pad_token_id,
            eos_token_id=self.tokenizer.eos_token_id
        )
        
        self.device = next(self.model.parameters()).device
        print(f"模型加载完成！设备: {self.device}")
        
    def generate_response(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        history: Optional[List[Dict]] = None,
        **kwargs
    ) -> str:
        """生成单条回复"""
        if self.model is None:
            self.load_model()
            
        # 构建对话
        messages = []
        
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
            
        if history:
            for msg in history:
                messages.append(msg)
                
        messages.append({"role": "user", "content": prompt})
        
        # 应用chat template
        try:
            full_prompt = self.tokenizer.apply_chat_template(
                messages,
                tokenize=False,
                add_generation_prompt=True
            )
        except:
            # 回退到简单格式
            full_prompt = ""
            for msg in messages:
                if msg["role"] == "system":
                    full_prompt += f"System: {msg['content']}\n"
                elif msg["role"] == "user":
                    full_prompt += f"User: {msg['content']}\n"
                elif msg["role"] == "assistant":
                    full_prompt += f"Assistant: {msg['content']}\n"
            full_prompt += "Assistant: "
        
        # 编码
        inputs = self.tokenizer(
            full_prompt,
            return_tensors="pt",
            truncation=True,
            max_length=4096
        ).to(self.device)
        
        # 生成
        with torch.no_grad():
            outputs = self.model.generate(
                **inputs,
                generation_config=self.generation_config,
                **kwargs
            )
        
        # 解码
        response = self.tokenizer.decode(
            outputs[0][inputs["input_ids"].shape[1]:],
            skip_special_tokens=True
        )
        
        return response.strip()
    
    def generate_batch(
        self,
        prompts: List[str],
        system_prompt: Optional[str] = None,
        **kwargs
    ) -> List[str]:
        """批量生成"""
        if self.model is None:
            self.load_model()
            
        results = []
        for prompt in prompts:
            result = self.generate_response(prompt, system_prompt, **kwargs)
            results.append(result)
            
        return results
    
    def is_loaded(self) -> bool:
        return self.model is not None
