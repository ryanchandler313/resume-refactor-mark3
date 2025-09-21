import json
import os
import requests
from typing import Dict, Any

class DirectLLMService:
    def __init__(self):
        # Get the current directory and build relative paths
        current_dir = os.path.dirname(os.path.abspath(__file__))
        base_dir = os.path.dirname(current_dir)
        
        config_path = os.path.join(base_dir, 'config', 'config.json')
        with open(config_path, 'r') as f:
            config = json.load(f)
        
        self.api_key = config['anthropic']['api_key']
        self.api_url = "https://api.anthropic.com/v1/messages"
        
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
        
        print("✅ Direct LLM Service initialized with Claude API via requests")
    
    def _make_claude_request(self, prompt: str, max_tokens: int = 4000) -> str:
        """Make a direct request to Claude API using requests"""
        headers = {
            "Content-Type": "application/json",
            "x-api-key": self.api_key,
            "anthropic-version": "2023-06-01"
        }
        
        data = {
            "model": "claude-3-haiku-20240307",
            "max_tokens": max_tokens,
            "messages": [
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        }
        
        response = requests.post(
            self.api_url,
            headers=headers,
            json=data,
            timeout=60
        )
        
        if response.status_code == 200:
            result = response.json()
            if 'content' in result and len(result['content']) > 0:
                return result['content'][0]['text']
            else:
                raise Exception(f"Unexpected API response format: {result}")
        else:
            raise Exception(f"API request failed with status {response.status_code}: {response.text}")
    
    async def process_resume(self, resume_text: str) -> Dict[str, Any]:
        """
        Process resume using direct Claude API call
        """
        print(f"🤖 Making direct Claude API call for resume parsing...")
        
        try:
            prompt = f"{self.resume_prompt}\n\nResume Text:\n{resume_text}\n\nTemplate:\n{json.dumps(self.resume_template, indent=2)}"
            
            response_text = self._make_claude_request(prompt)
            print(f"📝 Claude response length: {len(response_text)} characters")
            
            # Parse the JSON response
            try:
                parsed_data = json.loads(response_text)
                print(f"✅ Successfully parsed Claude response into JSON")
                print(f"📊 Extracted {len(parsed_data.get('experience', []))} experience entries")
                return parsed_data
            except json.JSONDecodeError as e:
                print(f"❌ Failed to parse Claude response as JSON: {e}")
                print(f"Raw response preview: {response_text[:200]}...")
                
                # Try to extract JSON from the response if it's wrapped in text
                if "```json" in response_text:
                    json_start = response_text.find("```json") + 7
                    json_end = response_text.find("```", json_start)
                    if json_end > json_start:
                        json_content = response_text[json_start:json_end].strip()
                        try:
                            parsed_data = json.loads(json_content)
                            print(f"✅ Successfully extracted JSON from Claude response")
                            print(f"📊 Extracted {len(parsed_data.get('experience', []))} experience entries")
                            return parsed_data
                        except json.JSONDecodeError:
                            pass
                elif "{" in response_text and "}" in response_text:
                    # Try to find JSON object in response
                    json_start = response_text.find("{")
                    json_end = response_text.rfind("}") + 1
                    if json_end > json_start:
                        json_content = response_text[json_start:json_end]
                        try:
                            parsed_data = json.loads(json_content)
                            print(f"✅ Successfully extracted JSON object from Claude response")
                            print(f"📊 Extracted {len(parsed_data.get('experience', []))} experience entries")
                            return parsed_data
                        except json.JSONDecodeError:
                            pass
                
                # Fallback with error information
                return {
                    "error": "Failed to parse Claude response",
                    "raw_response": response_text[:1000],
                    "personal_info": {"name": "Parse Error", "email": "", "phone": "", "address": {"city": "", "state": ""}},
                    "summary": "Claude API call succeeded but JSON parsing failed",
                    "experience": [],
                    "education": [],
                    "skills": []
                }
                
        except Exception as e:
            print(f"❌ Claude API call failed: {e}")
            return {
                "error": f"Claude API call failed: {str(e)}",
                "personal_info": {"name": "API Error", "email": "", "phone": "", "address": {"city": "", "state": ""}},
                "summary": "Failed to connect to Claude API",
                "experience": [],
                "education": [],
                "skills": []
            }
    
    async def process_job_description(self, job_text: str) -> Dict[str, Any]:
        """
        Process job description using direct Claude API call
        """
        print(f"🤖 Making direct Claude API call for job description parsing...")
        
        try:
            prompt = f"{self.job_prompt}\n\nJob Description Text:\n{job_text}\n\nTemplate:\n{json.dumps(self.job_template, indent=2)}"
            
            response_text = self._make_claude_request(prompt)
            print(f"📝 Claude response length: {len(response_text)} characters")
            
            try:
                parsed_data = json.loads(response_text)
                print(f"✅ Successfully parsed Claude job response into JSON")
                print(f"📊 Extracted {len(parsed_data.get('required_skills', []))} required skills")
                return parsed_data
            except json.JSONDecodeError as e:
                print(f"❌ Failed to parse Claude response as JSON: {e}")
                
                # Try to extract JSON from the response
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
                elif "{" in response_text and "}" in response_text:
                    json_start = response_text.find("{")
                    json_end = response_text.rfind("}") + 1
                    if json_end > json_start:
                        json_content = response_text[json_start:json_end]
                        try:
                            parsed_data = json.loads(json_content)
                            print(f"✅ Successfully extracted JSON object from Claude response")
                            return parsed_data
                        except json.JSONDecodeError:
                            pass
                
                # Fallback
                return {
                    "error": "Failed to parse Claude response",
                    "raw_response": response_text[:1000],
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
        Compare resume and job using direct Claude API call
        """
        print(f"🤖 Making direct Claude API call for resume-job comparison...")
        
        try:
            prompt = f"{self.comparison_prompt}\n\nResume Data:\n{json.dumps(resume_data, indent=2)}\n\nJob Description Data:\n{json.dumps(job_data, indent=2)}"
            
            response_text = self._make_claude_request(prompt)
            print(f"📝 Claude comparison response length: {len(response_text)} characters")
            
            try:
                parsed_data = json.loads(response_text)
                print(f"✅ Successfully parsed Claude comparison into JSON")
                return parsed_data
            except json.JSONDecodeError as e:
                print(f"❌ Failed to parse Claude comparison as JSON: {e}")
                
                # Try to extract JSON from the response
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
                elif "{" in response_text and "}" in response_text:
                    json_start = response_text.find("{")
                    json_end = response_text.rfind("}") + 1
                    if json_end > json_start:
                        json_content = response_text[json_start:json_end]
                        try:
                            parsed_data = json.loads(json_content)
                            print(f"✅ Successfully extracted JSON object from Claude comparison")
                            return parsed_data
                        except json.JSONDecodeError:
                            pass
                
                # Fallback comparison
                return {
                    "error": "Failed to parse Claude comparison",
                    "raw_response": response_text[:1000],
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