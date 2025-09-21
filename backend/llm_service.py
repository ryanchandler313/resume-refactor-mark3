import json
import os
import anthropic
from typing import Dict, Any

class LLMService:
    def __init__(self):
        # Get the current directory and build relative paths
        current_dir = os.path.dirname(os.path.abspath(__file__))
        base_dir = os.path.dirname(current_dir)
        
        config_path = os.path.join(base_dir, 'config', 'config.json')
        with open(config_path, 'r') as f:
            config = json.load(f)
        
        self.client = anthropic.Anthropic(
            api_key=config['anthropic']['api_key']
        )
        
        resume_template_path = os.path.join(base_dir, 'json_structures', 'resume_template.json')
        with open(resume_template_path, 'r') as f:
            self.resume_template = json.load(f)
        
        job_template_path = os.path.join(base_dir, 'json_structures', 'job_description_template.json')
        with open(job_template_path, 'r') as f:
            self.job_template = json.load(f)
        
        resume_prompt_path = os.path.join(base_dir, 'prompts', 'resume_parsing.txt')
        with open(resume_prompt_path, 'r') as f:
            self.resume_prompt = f.read()
        
        job_prompt_path = os.path.join(base_dir, 'prompts', 'job_parsing.txt')
        with open(job_prompt_path, 'r') as f:
            self.job_prompt = f.read()
        
        comparison_prompt_path = os.path.join(base_dir, 'prompts', 'comparison.txt')
        with open(comparison_prompt_path, 'r') as f:
            self.comparison_prompt = f.read()
    
    async def process_resume(self, resume_text: str) -> Dict[str, Any]:
        message = self.client.messages.create(
            model="claude-3-sonnet-20240229",
            max_tokens=4000,
            messages=[{
                "role": "user",
                "content": f"{self.resume_prompt}\n\nResume Text:\n{resume_text}\n\nTemplate:\n{json.dumps(self.resume_template, indent=2)}"
            }]
        )
        
        try:
            return json.loads(message.content[0].text)
        except json.JSONDecodeError:
            return {"error": "Failed to parse resume", "raw_response": message.content[0].text}
    
    async def process_job_description(self, job_text: str) -> Dict[str, Any]:
        message = self.client.messages.create(
            model="claude-3-sonnet-20240229",
            max_tokens=4000,
            messages=[{
                "role": "user",
                "content": f"{self.job_prompt}\n\nJob Description Text:\n{job_text}\n\nTemplate:\n{json.dumps(self.job_template, indent=2)}"
            }]
        )
        
        try:
            return json.loads(message.content[0].text)
        except json.JSONDecodeError:
            return {"error": "Failed to parse job description", "raw_response": message.content[0].text}
    
    async def compare_resume_job(self, resume_data: Dict[str, Any], job_data: Dict[str, Any]) -> Dict[str, Any]:
        message = self.client.messages.create(
            model="claude-3-sonnet-20240229",
            max_tokens=4000,
            messages=[{
                "role": "user",
                "content": f"{self.comparison_prompt}\n\nResume Data:\n{json.dumps(resume_data, indent=2)}\n\nJob Description Data:\n{json.dumps(job_data, indent=2)}"
            }]
        )
        
        try:
            return json.loads(message.content[0].text)
        except json.JSONDecodeError:
            return {"error": "Failed to generate comparison", "raw_response": message.content[0].text}