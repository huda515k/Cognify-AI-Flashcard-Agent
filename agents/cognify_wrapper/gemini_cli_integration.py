"""Gemini CLI Integration - Programmatic access to Gemini CLI for advanced features."""

import os
import json
import subprocess
import logging
from typing import Optional, Dict, Any, List
from pathlib import Path

_logger = logging.getLogger(__name__)


class GeminiCLIWrapper:
    """Wrapper for Gemini CLI that allows programmatic access without user interaction."""
    
    def __init__(self, api_key: str, cli_path: Optional[str] = None):
        """Initialize Gemini CLI wrapper.
        
        Args:
            api_key: Google API key
            cli_path: Path to gemini-cli directory (default: ../gemini-cli)
        """
        self.api_key = api_key
        self.cli_path = cli_path or str(Path(__file__).parent.parent.parent / "gemini-cli")
        self.env = os.environ.copy()
        self.env["GEMINI_API_KEY"] = api_key
        self.env["GEMINI_CLI_NON_INTERACTIVE"] = "true"
        self.env["GEMINI_CLI_OUTPUT_FORMAT"] = "json"
        
        # Check if CLI is available
        if not os.path.exists(self.cli_path):
            _logger.warning(f"Gemini CLI not found at {self.cli_path}")
            self.available = False
        else:
            self.available = True
            _logger.info(f"Gemini CLI available at {self.cli_path}")
    
    async def analyze_learning_patterns(
        self, 
        user_history: List[Dict[str, Any]], 
        performance_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Use Gemini CLI to analyze complex learning patterns.
        
        This uses Gemini CLI for better quota and advanced analysis capabilities.
        """
        if not self.available:
            return {"error": "Gemini CLI not available"}
        
        prompt = f"""Analyze this student's learning patterns and provide deep insights:

Performance Data:
{json.dumps(performance_data, indent=2)}

Recent History (last {len(user_history)} interactions):
{json.dumps(user_history[-10:], indent=2)}

Provide a comprehensive analysis including:
1. Learning style identification
2. Optimal study schedule recommendations
3. Weak areas that need attention
4. Strengths to leverage
5. Personalized learning strategy

Return as JSON with keys: learning_style, schedule_recommendations, weak_areas, strengths, strategy.
"""
        
        try:
            result = await self._call_cli(prompt)
            if isinstance(result, dict):
                return result
            elif isinstance(result, str):
                # Try to parse JSON from string
                try:
                    return json.loads(result)
                except:
                    return {"analysis": result}
            return {"error": "Unexpected response format"}
        except Exception as e:
            _logger.error(f"Gemini CLI analysis failed: {e}")
            return {"error": str(e)}
    
    async def generate_adaptive_content(
        self,
        flashcard_content: str,
        user_level: float,
        learning_style: Optional[str] = None
    ) -> Dict[str, Any]:
        """Generate adaptive learning content using Gemini CLI.
        
        Creates personalized content based on user's level and style.
        """
        if not self.available:
            return {"error": "Gemini CLI not available"}
        
        prompt = f"""Generate adaptive learning content for this flashcard:

Original Content:
{flashcard_content}

User Level: {user_level:.2f} (0.0 = beginner, 1.0 = advanced)
Learning Style: {learning_style or 'unknown'}

Generate:
1. Simplified explanation (if level < 0.5)
2. Standard explanation (if 0.5 <= level < 0.8)
3. Advanced explanation (if level >= 0.8)
4. Related concepts to explore
5. Practice questions at appropriate difficulty

Return as JSON with keys: simplified, standard, advanced, related_concepts, practice_questions.
"""
        
        try:
            result = await self._call_cli(prompt)
            if isinstance(result, dict):
                return result
            elif isinstance(result, str):
                try:
                    return json.loads(result)
                except:
                    return {"content": result}
            return {"error": "Unexpected response format"}
        except Exception as e:
            _logger.error(f"Gemini CLI content generation failed: {e}")
            return {"error": str(e)}
    
    async def deep_performance_analysis(
        self,
        current_session: Dict[str, Any],
        historical_data: Dict[str, Any],
        user_profile: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Deep AI-powered performance analysis using Gemini CLI.
        
        Uses Gemini CLI's advanced capabilities for comprehensive analysis.
        """
        if not self.available:
            return {"error": "Gemini CLI not available"}
        
        prompt = f"""Perform a deep AI analysis of this learning session:

Current Session:
{json.dumps(current_session, indent=2)}

Historical Data:
{json.dumps(historical_data, indent=2)}

User Profile:
{json.dumps(user_profile, indent=2)}

Provide:
1. Cognitive load assessment
2. Knowledge retention prediction
3. Optimal next steps
4. Risk factors for forgetting
5. Intervention recommendations

Return as JSON with detailed analysis.
"""
        
        try:
            result = await self._call_cli(prompt)
            if isinstance(result, dict):
                return result
            elif isinstance(result, str):
                try:
                    return json.loads(result)
                except:
                    return {"analysis": result}
            return {"error": "Unexpected response format"}
        except Exception as e:
            _logger.error(f"Gemini CLI deep analysis failed: {e}")
            return {"error": str(e)}
    
    async def _call_cli(self, prompt: str) -> Any:
        """Call Gemini CLI programmatically."""
        import asyncio
        
        # Use npx to run Gemini CLI non-interactively
        cmd = [
            "npx",
            "-y",
            "@google/gemini-cli",
            "-p", prompt,
            "--output-format", "json"
        ]
        
        try:
            process = await asyncio.create_subprocess_exec(
                *cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
                env=self.env,
                cwd=self.cli_path if os.path.exists(self.cli_path) else None
            )
            
            stdout, stderr = await process.communicate()
            
            if process.returncode != 0:
                error_msg = stderr.decode() if stderr else "Unknown error"
                _logger.error(f"Gemini CLI error: {error_msg}")
                raise Exception(f"CLI failed: {error_msg}")
            
            output = stdout.decode().strip()
            
            # Try to parse as JSON
            try:
                return json.loads(output)
            except json.JSONDecodeError:
                # If not JSON, return as string
                return output
                
        except FileNotFoundError:
            # Fallback: use direct API call if npx not available
            _logger.warning("npx not found, falling back to direct API")
            return await self._fallback_api_call(prompt)
        except Exception as e:
            _logger.error(f"CLI call failed: {e}")
            raise
    
    async def _fallback_api_call(self, prompt: str) -> str:
        """Fallback to direct API call if CLI not available."""
        try:
            import google.generativeai as genai
            genai.configure(api_key=self.api_key)
            model = genai.GenerativeModel('gemini-pro')
            response = model.generate_content(prompt)
            return response.text
        except Exception as e:
            _logger.error(f"Fallback API call failed: {e}")
            raise
