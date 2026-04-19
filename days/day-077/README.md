# Day 077 - Fine-tuning LLM Models

🎯 **Objective**
Learn to fine-tune large language models for specific domains and use cases.

📚 **Concepts Covered**
- When to fine-tune vs prompt engineering
- Dataset preparation
- Transfer learning
- LoRA and QLoRA techniques
- Evaluation metrics
- Cost-benefit analysis
- Hosting fine-tuned models

## Implementation

**Dataset Preparation:**
```python
import json
from datasets import Dataset

class FineTuningDataset:
    def __init__(self, data_path: str):
        self.data = self.load_and_prepare(data_path)
    
    def load_and_prepare(self, path: str) -> Dataset:
        """Load and format dataset for fine-tuning"""
        with open(path, 'r') as f:
            raw_data = json.load(f)
        
        # Convert to instruction format
        formatted = []
        for item in raw_data:
            formatted.append({
                "instruction": item["instruction"],
                "input": item.get("input", ""),
                "output": item["output"]
            })
        
        return Dataset.from_list(formatted)
    
    def save_to_jsonl(self, output_path: str):
        """Save in JSONL format for training"""
        with open(output_path, 'w') as f:
            for item in self.data:
                f.write(json.dumps(item) + '\n')
```

**Fine-tuning with LoRA:**
```python
from peft import LoraConfig, get_peft_model
from transformers import AutoModelForCausalLM, TrainingArguments
from trl import SFTTrainer

class LLMFineTuner:
    def __init__(self, model_name: str = "meta-llama/Llama-2-7b"):
        self.model_name = model_name
        
        # Load base model
        self.model = AutoModelForCausalLM.from_pretrained(
            model_name,
            load_in_4bit=True,  # Quantization
            device_map="auto"
        )
        
        # Configure LoRA
        self.lora_config = LoraConfig(
            r=16,
            lora_alpha=32,
            target_modules=["q_proj", "v_proj"],
            lora_dropout=0.05,
            bias="none",
            task_type="CAUSAL_LM"
        )
        
        self.model = get_peft_model(self.model, self.lora_config)
    
    def train(
        self,
        dataset: Dataset,
        output_dir: str,
        epochs: int = 3,
        batch_size: int = 4
    ):
        training_args = TrainingArguments(
            output_dir=output_dir,
            num_train_epochs=epochs,
            per_device_train_batch_size=batch_size,
            gradient_accumulation_steps=4,
            learning_rate=2e-4,
            fp16=True,
            logging_steps=10,
            save_strategy="epoch",
            evaluation_strategy="epoch"
        )
        
        trainer = SFTTrainer(
            model=self.model,
            args=training_args,
            train_dataset=dataset,
            dataset_text_field="text",
            max_seq_length=512
        )
        
        trainer.train()
        
        # Save fine-tuned model
        self.model.save_pretrained(output_dir)
```

🔍 **Real-World Context**
Domain-specific assistants (legal, medical, technical), brand voice alignment, specialized tasks, cost optimization
