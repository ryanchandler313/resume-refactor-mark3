import json
import os
import re
import requests
from typing import Dict, Any, List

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
            "model": "claude-3-5-sonnet-20241022",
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
    
    def _extract_json_from_response(self, response_text: str) -> Dict[str, Any]:
        """
        Enhanced JSON extraction from Claude response with multiple strategies
        """
        # Strategy 1: Try direct JSON parsing
        try:
            return json.loads(response_text)
        except json.JSONDecodeError:
            pass
        
        # Strategy 2: Extract from ```json code blocks
        if "```json" in response_text:
            json_start = response_text.find("```json") + 7
            json_end = response_text.find("```", json_start)
            if json_end > json_start:
                json_content = response_text[json_start:json_end].strip()
                try:
                    return json.loads(json_content)
                except json.JSONDecodeError:
                    pass
        
        # Strategy 3: Find the largest JSON object in the response
        brace_count = 0
        json_start = -1
        json_end = -1
        
        for i, char in enumerate(response_text):
            if char == '{':
                if brace_count == 0:
                    json_start = i
                brace_count += 1
            elif char == '}':
                brace_count -= 1
                if brace_count == 0 and json_start != -1:
                    json_end = i + 1
                    # Try to parse this potential JSON object
                    potential_json = response_text[json_start:json_end]
                    try:
                        parsed = json.loads(potential_json)
                        # Check if this looks like our expected comparison structure
                        if 'match_score' in parsed or 'improvement_opportunities' in parsed:
                            return parsed
                    except json.JSONDecodeError:
                        continue
        
        # Strategy 4: Handle text prefix before JSON (like "Here is the analysis:")
        # Look for the first { and extract the JSON from there
        first_brace = response_text.find('{')
        if first_brace != -1:
            print(f"🔍 Found first brace at position {first_brace}")
            # Find the matching closing brace by counting braces
            brace_count = 0
            json_end = -1
            for i in range(first_brace, len(response_text)):
                if response_text[i] == '{':
                    brace_count += 1
                elif response_text[i] == '}':
                    brace_count -= 1
                    if brace_count == 0:
                        json_end = i + 1
                        break
            
            if json_end > first_brace:
                potential_json = response_text[first_brace:json_end]
                print(f"🔍 Extracted JSON length: {len(potential_json)} chars")
                print(f"🔍 JSON preview: {potential_json[:200]}...")
                try:
                    parsed = json.loads(potential_json)
                    # Validate it looks like a comparison response
                    if isinstance(parsed, dict) and ('match_score' in parsed or 'improvement_opportunities' in parsed):
                        print(f"✅ Strategy 4 success: Found valid comparison JSON")
                        return parsed
                except json.JSONDecodeError as e:
                    print(f"❌ Strategy 4 JSON decode error: {e}")
                    pass
        
        # Strategy 5: Try line-by-line approach for malformed JSON
        lines = response_text.split('\n')
        json_lines = []
        in_json = False
        brace_count = 0
        
        for line in lines:
            line = line.strip()
            if not in_json and line.startswith('{'):
                in_json = True
                json_lines.append(line)
                brace_count += line.count('{') - line.count('}')
            elif in_json:
                json_lines.append(line)
                brace_count += line.count('{') - line.count('}')
                if brace_count <= 0:
                    break
        
        if json_lines:
            try:
                potential_json = '\n'.join(json_lines)
                return json.loads(potential_json)
            except json.JSONDecodeError:
                pass
        
        # Strategy 6: Clean up common JSON syntax errors and retry
        if first_brace != -1:
            # Get the JSON section again for cleaning
            brace_count = 0
            json_end = -1
            for i in range(first_brace, len(response_text)):
                if response_text[i] == '{':
                    brace_count += 1
                elif response_text[i] == '}':
                    brace_count -= 1
                    if brace_count == 0:
                        json_end = i + 1
                        break
            
            if json_end > first_brace:
                potential_json = response_text[first_brace:json_end]
                
                # Clean up common issues
                # Remove trailing commas
                potential_json = re.sub(r',\s*}', '}', potential_json)
                potential_json = re.sub(r',\s*]', ']', potential_json)
                
                # More aggressive unquoted property name fixing
                # Match word followed by colon, but not if already quoted
                potential_json = re.sub(r'(?<!")(\w+)(?!"):', r'"\1":', potential_json)
                
                # Fix already quoted properties that got double-quoted
                potential_json = re.sub(r'""(\w+)"":', r'"\1":', potential_json)
                
                # Fix common formatting issues
                potential_json = re.sub(r'}\s*,\s*}', '}}', potential_json)  # Remove extra commas before closing braces
                
                try:
                    parsed = json.loads(potential_json)
                    print(f"✅ Strategy 6 success: Cleaned and parsed JSON")
                    return parsed
                except json.JSONDecodeError as e:
                    print(f"❌ Strategy 6 failed: {e}")
                    pass
        
        # If all strategies fail, return None
        return None

    async def compare_resume_job(self, resume_data: Dict[str, Any], job_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Compare resume and job using direct Claude API call
        """
        print(f"🤖 Making direct Claude API call for resume-job comparison...")
        
        try:
            prompt = f"{self.comparison_prompt}\n\nResume Data:\n{json.dumps(resume_data, indent=2)}\n\nJob Description Data:\n{json.dumps(job_data, indent=2)}"
            
            response_text = self._make_claude_request(prompt, max_tokens=8000)  # Claude Sonnet supports much higher limits
            print(f"📝 Claude comparison response length: {len(response_text)} characters")
            
            # Use enhanced JSON extraction
            parsed_data = self._extract_json_from_response(response_text)
            
            if parsed_data:
                print(f"✅ Successfully parsed Claude comparison into JSON")
                print(f"🔍 Extracted keys: {list(parsed_data.keys())}")
                # Validate the structure has required fields for embedded approach
                if 'improved_resume' not in parsed_data:
                    print(f"⚠️ Warning: Missing improved_resume in response")
                    parsed_data['improved_resume'] = {}
                
                if 'match_score' not in parsed_data:
                    print(f"⚠️ Warning: Missing match_score in response")
                    parsed_data['match_score'] = {
                        'overall_score': 50,
                        'technical_skills_score': 50,
                        'experience_score': 50,
                        'education_score': 50,
                        'soft_skills_score': 50,
                        'keywords_score': 50,
                        'ats_score': 50
                    }
                
                if 'good_matches' not in parsed_data:
                    print(f"⚠️ Warning: Missing good_matches in response")
                    parsed_data['good_matches'] = []
                
                # Keep the embedded structure - DO NOT convert to flat format
                # The frontend should work directly with the embedded improved_resume structure
                print(f"🔧 Using embedded structure - improved_resume contains improvements inline")
                
                return parsed_data
            else:
                print(f"❌ All JSON extraction strategies failed")
                print(f"📄 Raw response preview: {response_text[:500]}...")
                
                # Enhanced fallback with embedded structure expected by frontend
                return {
                    "error": "Failed to parse Claude comparison",
                    "raw_response": response_text[:2000],
                    "match_score": {
                        "overall_score": 50,
                        "technical_skills_score": 50,
                        "experience_score": 50,
                        "education_score": 50,
                        "soft_skills_score": 50,
                        "keywords_score": 50,
                        "ats_score": 50
                    },
                    "matching_skills": [],
                    "missing_skills": [],
                    "good_matches": [],
                    "improved_resume": {},  # Empty embedded structure
                    "estimated_total_improvement": 0
                }
                
        except Exception as e:
            print(f"❌ Claude comparison API call failed: {e}")
            return {
                "error": f"Claude API call failed: {str(e)}",
                "match_score": {
                    "overall_score": 0,
                    "technical_skills_score": 0,
                    "experience_score": 0,
                    "education_score": 0,
                    "soft_skills_score": 0,
                    "keywords_score": 0,
                    "ats_score": 0
                },
                "matching_skills": [],
                "missing_skills": [],
                "good_matches": [],
                "improvement_opportunities": [],
                "missing_information_suggestions": [],
                "overall_recommendations": [],
                "estimated_total_improvement": 0
            }
    
    async def apply_improvements_to_resume(self, original_resume: Dict[str, Any], applied_improvements: Dict[str, str]) -> Dict[str, Any]:
        """
        Apply the selected improvements to the original resume structure
        """
        print(f"🔧 Applying {len(applied_improvements)} improvements to resume...")
        
        try:
            # Create the improvement application prompt
            prompt = f"""You are a professional resume writer. Take the original resume data and apply the specific improvements that the user has selected.

CRITICAL INSTRUCTIONS:
- ONLY apply the improvements that are provided in the applied_improvements list
- Do NOT add any information that wasn't in the original resume or the improvements
- Maintain the exact same JSON structure as the original resume
- Simply update the relevant fields with the improved text provided by the user
- Keep ALL other fields exactly the same - preserve EVERY piece of original information
- NEVER remove any achievements, responsibilities, skills, education details, or other content
- ONLY replace text where specific improvements are provided
- If an improvement_id references a specific section, update only that section's text

Original Resume Data:
{json.dumps(original_resume, indent=2)}

Applied Improvements (improvement_id -> selected_text):
{json.dumps(applied_improvements, indent=2)}

Instructions:
1. Go through each improvement ID and find the corresponding section in the original resume
2. Replace the relevant text with the improved version provided
3. Return the complete updated resume JSON structure
4. Ensure all field names and structure remain identical to the original

Return ONLY the updated resume JSON structure, no other text or explanation."""
            
            response_text = self._make_claude_request(prompt, max_tokens=6000)
            print(f"📝 Claude improvement application response length: {len(response_text)} characters")
            
            # Use enhanced JSON extraction
            improved_resume = self._extract_json_from_response(response_text)
            
            if improved_resume:
                print(f"✅ Successfully applied improvements to resume")
                return improved_resume
            else:
                print(f"❌ Failed to parse improved resume, returning original with manual improvements")
                # Fallback: manually apply improvements to original structure
                return self._manual_apply_improvements(original_resume, applied_improvements)
                
        except Exception as e:
            print(f"❌ Failed to apply improvements via Claude: {e}")
            # Fallback to manual application
            return self._manual_apply_improvements(original_resume, applied_improvements)
    
    def _manual_apply_improvements(self, original_resume: Dict[str, Any], applied_improvements: Dict[str, str]) -> Dict[str, Any]:
        """
        Manually apply improvements as a fallback when Claude fails
        """
        print(f"🔧 Manually applying improvements as fallback...")
        
        # Create a deep copy of the original resume
        import copy
        improved_resume = copy.deepcopy(original_resume)
        
        # Apply improvements based on improvement IDs
        for improvement_id, improved_text in applied_improvements.items():
            if improvement_id.startswith('summary_'):
                # Apply to summary section
                improved_resume['summary'] = improved_text
            elif improvement_id.startswith('exp_') and '_' in improvement_id:
                # Parse experience improvement ID (e.g., "exp_1_achievements")
                parts = improvement_id.split('_')
                if len(parts) >= 3:
                    try:
                        exp_index = int(parts[1])
                        field = '_'.join(parts[2:])  # e.g., "achievements" or "description"
                        
                        if exp_index < len(improved_resume.get('experience', [])):
                            exp = improved_resume['experience'][exp_index]
                            
                            if field == 'achievements':
                                # Add to achievements array if it doesn't exist
                                if 'achievements' not in exp:
                                    exp['achievements'] = []
                                exp['achievements'].append(improved_text)
                            elif field == 'description':
                                exp['description'] = improved_text
                            elif field == 'responsibilities':
                                if 'responsibilities' not in exp:
                                    exp['responsibilities'] = []
                                exp['responsibilities'].append(improved_text)
                            else:
                                # Generic field update
                                exp[field] = improved_text
                    except (ValueError, IndexError):
                        print(f"⚠️ Could not parse experience improvement ID: {improvement_id}")
            elif improvement_id.startswith('skills_'):
                # Apply to skills section - for now, add to a new skills list
                if 'skills' not in improved_resume:
                    improved_resume['skills'] = []
                if isinstance(improved_resume['skills'], list):
                    # Add new skills from the improvement text
                    new_skills = [skill.strip() for skill in improved_text.replace('Add: ', '').split(',')]
                    improved_resume['skills'].extend(new_skills)
                else:
                    # If skills is already a complex object, add to it
                    if 'additional_skills' not in improved_resume['skills']:
                        improved_resume['skills']['additional_skills'] = []
                    new_skills = [skill.strip() for skill in improved_text.replace('Add: ', '').split(',')]
                    improved_resume['skills']['additional_skills'].extend(new_skills)
        
        # Add metadata about applied improvements
        improved_resume['_metadata'] = {
            'applied_improvements_count': len(applied_improvements),
            'improvement_method': 'manual_fallback',
            'note': 'Improvements applied using manual fallback method'
        }
        
        return improved_resume
    
    def _extract_improvement_opportunities_from_embedded(self, improved_resume: Dict[str, Any]) -> list:
        """
        Extract improvement opportunities from the embedded resume structure
        and convert to flat format for frontend compatibility
        """
        opportunities = []
        
        # Extract from summary improvements
        if 'summary' in improved_resume and 'improvements' in improved_resume['summary']:
            for imp in improved_resume['summary']['improvements']:
                opportunities.append({
                    'id': imp.get('id', f'summary_{len(opportunities)}'),
                    'section': 'summary',
                    'category': 'content_improvement',
                    'priority': imp.get('priority', 'medium'),
                    'impact_percentage': imp.get('impact_percentage', 10),
                    'current_text': improved_resume['summary'].get('current_text', ''),
                    'issue_description': imp.get('issue_description', ''),
                    'suggestions': imp.get('suggestions', []),
                    'allow_custom': imp.get('allow_custom', True),
                    'missing_info_note': None
                })
        
        # Extract from experience improvements
        if 'experience' in improved_resume:
            for exp_idx, exp in enumerate(improved_resume['experience']):
                if 'improvements' in exp:
                    for imp in exp['improvements']:
                        opportunities.append({
                            'id': imp.get('id', f'exp_{exp_idx}_{len(opportunities)}'),
                            'section': f'experience_{exp_idx}',
                            'category': 'content_improvement',
                            'priority': imp.get('priority', 'medium'),
                            'impact_percentage': imp.get('impact_percentage', 10),
                            'current_text': imp.get('current_text', ''),
                            'issue_description': imp.get('issue_description', ''),
                            'suggestions': imp.get('suggestions', []),
                            'allow_custom': imp.get('allow_custom', True),
                            'missing_info_note': None
                        })
        
        # Extract from skills improvements
        if 'skills' in improved_resume and 'improvements' in improved_resume['skills']:
            for imp in improved_resume['skills']['improvements']:
                opportunities.append({
                    'id': imp.get('id', f'skills_{len(opportunities)}'),
                    'section': 'skills',
                    'category': 'keyword_optimization',
                    'priority': imp.get('priority', 'medium'),
                    'impact_percentage': imp.get('impact_percentage', 10),
                    'current_text': None,
                    'issue_description': imp.get('issue_description', ''),
                    'suggestions': imp.get('suggestions', []),
                    'allow_custom': imp.get('allow_custom', True),
                    'missing_info_note': None
                })
        
        print(f"🔄 Converted embedded structure to {len(opportunities)} improvement opportunities")
        return opportunities