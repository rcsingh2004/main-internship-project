import google.generativeai as genai
import os
from typing import List, Optional, Dict
from config.settings import AppConfig

class GeminiClient:
    """Handles Google Gemini API interactions for content processing and chat."""
    
    def __init__(self):
        self.config = AppConfig()
        self.api_key = os.getenv('GOOGLE_API_KEY')
        
        if not self.api_key:
            raise Exception("Google API key not found. Please set GOOGLE_API_KEY in your environment variables.")
        
        # Configure Gemini
        genai.configure(api_key=self.api_key)
        self.model = genai.GenerativeModel('gemini-1.5-flash')
    
    def summarize_text(self, text: str, max_length: int = 500) -> str:
        """
        Generate a summary of the provided text.
        
        Args:
            text: Text to summarize
            max_length: Maximum length of summary
            
        Returns:
            str: Generated summary
        """
        try:
            prompt = f"""
            Please provide a concise summary of the following text in approximately {max_length} words or less.
            Focus on the main points and key information:
            
            {text}
            """
            
            response = self.model.generate_content(prompt)
            return response.text
            
        except Exception as e:
            raise Exception(f"Error generating summary: {str(e)}")
    
    def extract_key_points(self, text: str, num_points: int = 5) -> List[str]:
        """
        Extract key points from the provided text.
        
        Args:
            text: Text to analyze
            num_points: Number of key points to extract
            
        Returns:
            list: List of key points
        """
        try:
            prompt = f"""
            Extract the {num_points} most important key points from the following text.
            Present each point as a clear, concise statement:
            
            {text}
            """
            
            response = self.model.generate_content(prompt)
            
            # Parse response into list of points
            points = []
            lines = response.text.strip().split('\n')
            
            for line in lines:
                line = line.strip()
                if line and (line.startswith('-') or line.startswith('') or line.startswith('*') or line[0].isdigit()):
                    # Remove bullet points and numbering
                    point = re.sub(r'^[-*\d\.\s]+', '', line).strip()
                    if point:
                        points.append(point)
            
            return points[:num_points] if points else [response.text]
            
        except Exception as e:
            raise Exception(f"Error extracting key points: {str(e)}")
    
    def generate_questions(self, text: str, num_questions: int = 5) -> List[str]:
        """
        Generate questions based on the provided text.
        
        Args:
            text: Text to generate questions from
            num_questions: Number of questions to generate
            
        Returns:
            list: List of generated questions
        """
        try:
            prompt = f"""
            Generate {num_questions} thoughtful questions based on the following text.
            Questions should be relevant, insightful, and help deepen understanding:
            
            {text}
            """
            
            response = self.model.generate_content(prompt)
            
            # Parse response into list of questions
            questions = []
            lines = response.text.strip().split('\n')
            
            for line in lines:
                line = line.strip()
                if line and (line.startswith('-') or line.startswith('') or line.startswith('*') or line[0].isdigit() or line.endswith('?')):
                    # Remove bullet points and numbering
                    question = re.sub(r'^[-*\d\.\s]+', '', line).strip()
                    if question and question.endswith('?'):
                        questions.append(question)
            
            return questions[:num_questions] if questions else [response.text]
            
        except Exception as e:
            raise Exception(f"Error generating questions: {str(e)}")
    
    def chat_response(self, message: str, context: str = "", chat_history: List[Dict] = None) -> str:
        """
        Generate a chat response using Gemini.
        
        Args:
            message: User message
            context: Additional context (e.g., from uploaded content)
            chat_history: Previous conversation history
            
        Returns:
            str: AI response
        """
        try:
            # Build context-aware prompt
            prompt_parts = []
            
            if context:
                prompt_parts.append(f"Context from uploaded content:\n{context}\n")
            
            if chat_history:
                prompt_parts.append("Previous conversation:")
                for msg in chat_history[-5:]:  # Last 5 messages for context
                    role = "User" if msg["role"] == "user" else "Assistant"
                    prompt_parts.append(f"{role}: {msg['content']}")
                prompt_parts.append("")
            
            prompt_parts.append(f"User: {message}")
            prompt_parts.append("Assistant:")
            
            full_prompt = "\n".join(prompt_parts)
            
            response = self.model.generate_content(full_prompt)
            return response.text
            
        except Exception as e:
            raise Exception(f"Error generating chat response: {str(e)}")
    
    def analyze_sentiment(self, text: str) -> Dict:
        """
        Analyze sentiment of the provided text.
        
        Args:
            text: Text to analyze
            
        Returns:
            dict: Sentiment analysis results
        """
        try:
            prompt = f"""
            Analyze the sentiment of the following text and provide:
            1. Overall sentiment (positive, negative, neutral)
            2. Confidence score (0-1)
            3. Key emotional indicators
            
            Text: {text}
            """
            
            response = self.model.generate_content(prompt)
            return {"analysis": response.text}
            
        except Exception as e:
            raise Exception(f"Error analyzing sentiment: {str(e)}")
    
    def translate_text(self, text: str, target_language: str) -> str:
        """
        Translate text to target language.
        
        Args:
            text: Text to translate
            target_language: Target language code (e.g., 'es', 'fr', 'de')
            
        Returns:
            str: Translated text
        """
        try:
            prompt = f"""
            Translate the following text to {target_language}:
            
            {text}
            """
            
            response = self.model.generate_content(prompt)
            return response.text
            
        except Exception as e:
            raise Exception(f"Error translating text: {str(e)}")

import re
