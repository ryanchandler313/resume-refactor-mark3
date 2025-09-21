import json
import os
import anthropic
from typing import Dict, Any

class RealLLMService:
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
        
        print("✅ Real LLM Service initialized with Anthropic Claude API")
    
    async def process_resume(self, resume_text: str) -> Dict[str, Any]:
        """
        Process resume using real Anthropic Claude API
        """
        print(f"🤖 Making Claude API call for resume parsing...")
        
        try:
            message = self.client.messages.create(
                model="claude-3-haiku-20240307",  # Using Haiku for faster responses
                max_tokens=4000,
                messages=[{
                    "role": "user",
                    "content": f"{self.resume_prompt}\n\nResume Text:\n{resume_text}\n\nTemplate:\n{json.dumps(self.resume_template, indent=2)}"
                }]
            )
            
            response_text = message.content[0].text
            print(f"📝 Claude response length: {len(response_text)} characters")
            
            # Parse the JSON response
            try:
                parsed_data = json.loads(response_text)
                print(f"✅ Successfully parsed Claude response into JSON")
                return parsed_data
            except json.JSONDecodeError as e:
                print(f"❌ Failed to parse Claude response as JSON: {e}")
                print(f"Raw response: {response_text[:500]}...")
                
                # Try to extract JSON from the response if it's wrapped in text
                if "```json" in response_text:
                    json_start = response_text.find("```json") + 7
                    json_end = response_text.find("```", json_start)
                    if json_end > json_start:
                        json_content = response_text[json_start:json_end].strip()
                        try:
                            parsed_data = json.loads(json_content)
                            print(f"✅ Successfully extracted JSON from Claude response")
                            return parsed_data
                        except json.JSONDecodeError:
                            pass
                
                # Fallback with error information
                return {
                    "error": "Failed to parse Claude response",
                    "raw_response": response_text,
                    "personal_info": {"name": "Parse Error", "email": "", "phone": ""},
                    "summary": "Claude API call succeeded but JSON parsing failed",
                    "experience": [],
                    "education": [],
                    "skills": []
                }
                
        except Exception as e:
            print(f"❌ Claude API call failed: {e}")
            return {
                "error": f"Claude API call failed: {str(e)}",
                "personal_info": {"name": "API Error", "email": "", "phone": ""},
                "summary": "Failed to connect to Claude API",
                "experience": [],
                "education": [],
                "skills": []
            }
    
    async def process_job_description(self, job_text: str) -> Dict[str, Any]:
        """
        Process job description using real Anthropic Claude API
        """
        print(f"🤖 Making Claude API call for job description parsing...")
        
        try:
            message = self.client.messages.create(
                model="claude-3-haiku-20240307",
                max_tokens=4000,
                messages=[{
                    "role": "user",
                    "content": f"{self.job_prompt}\n\nJob Description Text:\n{job_text}\n\nTemplate:\n{json.dumps(self.job_template, indent=2)}"
                }]
            )
            
            response_text = message.content[0].text
            print(f"📝 Claude response length: {len(response_text)} characters")
            
            try:
                parsed_data = json.loads(response_text)
                print(f"✅ Successfully parsed Claude response into JSON")
                return parsed_data
            except json.JSONDecodeError as e:
                print(f"❌ Failed to parse Claude response as JSON: {e}")
                
                # Try to extract JSON from the response if it's wrapped in text
                if "```json" in response_text:
                    json_start = response_text.find("```json") + 7
                    json_end = response_text.find("```", json_start)
                    if json_end > json_start:
                        json_content = response_text[json_start:json_end].strip()
                        try:
                            parsed_data = json.loads(json_content)
                            print(f"✅ Successfully extracted JSON from Claude response")
                            return parsed_data
                        except json.JSONDecodeError:
                            pass
                
                # Fallback
                return {
                    "error": "Failed to parse Claude response",
                    "raw_response": response_text,
                    "position_title": "Parse Error",
                    "company_name": "Company",
                    "location": "Location",
                    "required_skills": [],
                    "preferred_skills": [],
                    "experience_required": "",
                    "education_required": "",
                    "responsibilities": [],
                    "benefits": [],
                    "job_type": "Full-time"
                }
                
        except Exception as e:
            print(f"❌ Claude API call failed: {e}")
            return {
                "error": f"Claude API call failed: {str(e)}",
                "position_title": "API Error",
                "company_name": "Company",
                "location": "Location",
                "required_skills": [],
                "preferred_skills": [],
                "experience_required": "",
                "education_required": "",
                "responsibilities": [],
                "benefits": [],
                "job_type": "Full-time"
            }
    
    async def compare_resume_job(self, resume_data: Dict[str, Any], job_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Compare resume and job using real Anthropic Claude API
        """
        print(f"🤖 Making Claude API call for resume-job comparison...")
        
        try:
            message = self.client.messages.create(
                model="claude-3-haiku-20240307",
                max_tokens=4000,
                messages=[{
                    "role": "user",
                    "content": f"{self.comparison_prompt}\n\nResume Data:\n{json.dumps(resume_data, indent=2)}\n\nJob Description Data:\n{json.dumps(job_data, indent=2)}"
                }]
            )
            
            response_text = message.content[0].text
            print(f"📝 Claude comparison response length: {len(response_text)} characters")
            
            try:
                parsed_data = json.loads(response_text)
                print(f"✅ Successfully parsed Claude comparison into JSON")
                return parsed_data
            except json.JSONDecodeError as e:
                print(f"❌ Failed to parse Claude comparison as JSON: {e}")
                
                # Try to extract JSON from the response if it's wrapped in text
                if "```json" in response_text:
                    json_start = response_text.find("```json") + 7
                    json_end = response_text.find("```", json_start)
                    if json_end > json_start:
                        json_content = response_text[json_start:json_end].strip()
                        try:
                            parsed_data = json.loads(json_content)
                            print(f"✅ Successfully extracted JSON from Claude comparison")
                            return parsed_data
                        except json.JSONDecodeError:
                            pass
                
                # Fallback comparison
                return {
                    "error": "Failed to parse Claude comparison",
                    "raw_response": response_text,
                    "overall_match_score": 50,
                    "improvements": [],
                    "matching_skills": [],
                    "missing_skills": []
                }
                
        except Exception as e:
            print(f"❌ Claude comparison API call failed: {e}")
            return {
                "error": f"Claude API call failed: {str(e)}",
                "overall_match_score": 0,
                "improvements": [],
                "matching_skills": [],
                "missing_skills": []
            }