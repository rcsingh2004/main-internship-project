import re
from youtube_transcript_api import YouTubeTranscriptApi
from pytube import YouTube
from typing import Optional, List, Dict

class YouTubeExtractor:
    def __init__(self):
        self.youtube_url_patterns = [
            re.compile(r"(?:https?://)?(?:www\.)?youtube\.com/watch\?v=([a-zA-Z0-9_-]{11})"),
            re.compile(r"(?:https?://)?(?:www\.)?youtu\.be/([a-zA-Z0-9_-]{11})"),
            re.compile(r"(?:https?://)?(?:www\.)?youtube\.com/embed/([a-zA-Z0-9_-]{11})"),
            re.compile(r"(?:https?://)?(?:www\.)?youtube\.com/v/([a-zA-Z0-9_-]{11})"),
            re.compile(r"(?:https?://)?(?:www\.)?youtube\.com/shorts/([a-zA-Z0-9_-]{11})"),
            re.compile(r"(?:https?://)?(?:www\.)?youtube\.com/watch\?.*v=([a-zA-Z0-9_-]{11})"),
        ]
        self.transcript_api = YouTubeTranscriptApi()
    
    def extract_video_id(self, url: str) -> Optional[str]:
        """Extract video ID from various YouTube URL formats"""
        if not url:
            return None
        url = url.strip()
        for pattern in self.youtube_url_patterns:
            match = pattern.search(url)
            if match:
                video_id = match.group(1)
                if len(video_id) == 11:
                    return video_id
        return None
    
    def extract_transcript(self, url: str) -> str:
        """Extract transcript with multiple fallback methods"""
        try:
            video_id = self.extract_video_id(url)
            if not video_id:
                raise Exception(f"Could not extract video ID from URL: {url}")
            
            # Method 1: Try to get transcript using youtube-transcript-api
            transcript_text = self._try_transcript_api(video_id)
            if transcript_text:
                return transcript_text
            
            # Method 2: Try to get auto-generated transcripts
            transcript_text = self._try_auto_generated_transcript(video_id)
            if transcript_text:
                return transcript_text
            
            # Method 3: Try to get captions from different languages
            transcript_text = self._try_multiple_languages(video_id)
            if transcript_text:
                return transcript_text
            
            # Method 4: Extract content from video metadata and description
            content_text = self._extract_from_metadata(video_id)
            if content_text:
                return content_text
            
            # If all methods fail, provide video information
            return self._get_fallback_content(video_id)
            
        except Exception as e:
            error_msg = str(e)
            if "No transcripts were found" in error_msg:
                # Try fallback methods
                try:
                    video_id = self.extract_video_id(url)
                    if video_id:
                        return self._get_fallback_content(video_id)
                except:
                    pass
                raise Exception("No transcripts available for this video. Please try a different video or provide the content manually.")
            elif "Video unavailable" in error_msg:
                raise Exception("Video is unavailable or private.")
            else:
                raise Exception(f"Error extracting content: {error_msg}")
    
    def _try_transcript_api(self, video_id: str) -> Optional[str]:
        """Try to get transcript using the standard API"""
        try:
            transcript_list = self.transcript_api.fetch(video_id)
            
            transcript_text = ""
            for segment in transcript_list:
                if hasattr(segment, 'text'):
                    transcript_text += segment.text + " "
                elif isinstance(segment, dict) and 'text' in segment:
                    transcript_text += segment['text'] + " "
                else:
                    transcript_text += str(segment) + " "
            
            return transcript_text.strip() if transcript_text.strip() else None
        except:
            return None
    
    def _try_auto_generated_transcript(self, video_id: str) -> Optional[str]:
        """Try to get auto-generated transcripts"""
        try:
            # Try to get transcript list and find auto-generated ones
            transcript_list = self.transcript_api.list_transcripts(video_id)
            
            # Try auto-generated transcripts first
            for transcript in transcript_list:
                if transcript.is_generated:
                    try:
                        transcript_data = transcript.fetch()
                        transcript_text = ""
                        for segment in transcript_data:
                            if hasattr(segment, 'text'):
                                transcript_text += segment.text + " "
                            elif isinstance(segment, dict) and 'text' in segment:
                                transcript_text += segment['text'] + " "
                            else:
                                transcript_text += str(segment) + " "
                        
                        if transcript_text.strip():
                            return transcript_text.strip()
                    except:
                        continue
            
            return None
        except:
            return None
    
    def _try_multiple_languages(self, video_id: str) -> Optional[str]:
        """Try to get transcripts in multiple languages"""
        try:
            transcript_list = self.transcript_api.list_transcripts(video_id)
            
            # Try different languages
            languages_to_try = ['en', 'en-US', 'en-GB', 'es', 'fr', 'de', 'it', 'pt', 'ru', 'ja', 'ko', 'zh', 'hi']
            
            for lang in languages_to_try:
                try:
                    transcript = transcript_list.find_transcript([lang])
                    transcript_data = transcript.fetch()
                    
                    transcript_text = ""
                    for segment in transcript_data:
                        if hasattr(segment, 'text'):
                            transcript_text += segment.text + " "
                        elif isinstance(segment, dict) and 'text' in segment:
                            transcript_text += segment['text'] + " "
                        else:
                            transcript_text += str(segment) + " "
                    
                    if transcript_text.strip():
                        return transcript_text.strip()
                except:
                    continue
            
            return None
        except:
            return None
    
    def _extract_from_metadata(self, video_id: str) -> Optional[str]:
        """Extract content from video metadata, description, and title"""
        try:
            video_info = self.get_video_info(video_id)
            if "error" in video_info:
                return None
            
            content_parts = []
            
            # Add title
            if video_info.get("title"):
                content_parts.append(f"Title: {video_info['title']}")
            
            # Add description (first 2000 characters)
            if video_info.get("description"):
                description = video_info["description"]
                if len(description) > 2000:
                    description = description[:2000] + "..."
                content_parts.append(f"Description: {description}")
            
            # Add author
            if video_info.get("author"):
                content_parts.append(f"Channel: {video_info['author']}")
            
            # Add keywords
            if video_info.get("keywords"):
                keywords = ", ".join(video_info["keywords"][:10])  # Limit to first 10 keywords
                content_parts.append(f"Keywords: {keywords}")
            
            # Add video details
            if video_info.get("length"):
                minutes = video_id["length"] // 60
                seconds = video_id["length"] % 60
                content_parts.append(f"Duration: {minutes}:{seconds:02d}")
            
            if video_info.get("views"):
                content_parts.append(f"Views: {video_info['views']:,}")
            
            if video_info.get("publish_date"):
                content_parts.append(f"Published: {video_info['publish_date']}")
            
            return "\n\n".join(content_parts) if content_parts else None
            
        except Exception as e:
            return None
    
    def _get_fallback_content(self, video_id: str) -> str:
        """Get fallback content when no transcript is available"""
        try:
            video_info = self.get_video_info(video_id)
            if "error" in video_info:
                return f"Video ID: {video_id}\n\nNote: This video does not have transcripts available. Please provide the content manually or try a different video."
            
            content_parts = []
            
            # Add title
            if video_info.get("title"):
                content_parts.append(f"Title: {video_info['title']}")
            
            # Add description (first 3000 characters)
            if video_info.get("description"):
                description = video_info["description"]
                if len(description) > 3000:
                    description = description[:3000] + "..."
                content_parts.append(f"Description: {description}")
            
            # Add author
            if video_info.get("author"):
                content_parts.append(f"Channel: {video_info['author']}")
            
            # Add keywords
            if video_info.get("keywords"):
                keywords = ", ".join(video_info["keywords"][:15])  # Limit to first 15 keywords
                content_parts.append(f"Keywords: {keywords}")
            
            # Add video details
            if video_info.get("length"):
                minutes = video_info["length"] // 60
                seconds = video_info["length"] % 60
                content_parts.append(f"Duration: {minutes}:{seconds:02d}")
            
            if video_info.get("views"):
                content_parts.append(f"Views: {video_info['views']:,}")
            
            if video_info.get("publish_date"):
                content_parts.append(f"Published: {video_info['publish_date']}")
            
            # Add note about transcript availability
            content_parts.append("\nNote: This video does not have transcripts available. The above information is extracted from video metadata. For better analysis, please provide the video content manually or try a different video.")
            
            return "\n\n".join(content_parts)
            
        except Exception as e:
            return f"Video ID: {video_id}\n\nNote: This video does not have transcripts available. Please provide the content manually or try a different video."
    
    def get_video_info(self, video_id: str) -> Dict:
        """Get comprehensive video information using pytube"""
        try:
            video_url = f"https://www.youtube.com/watch?v={video_id}"
            yt = YouTube(video_url)
            
            return {
                "title": yt.title,
                "description": yt.description,
                "author": yt.author,
                "length": yt.length,
                "views": yt.views,
                "publish_date": yt.publish_date,
                "keywords": yt.keywords,
                "thumbnail_url": yt.thumbnail_url,
                "video_url": video_url
            }
        except Exception as e:
            return {"error": f"Failed to get video info: {str(e)}"}
    
    def validate_url(self, url: str) -> Dict:
        """Validate YouTube URL and return detailed information"""
        result = {"valid": False, "video_id": None, "error": None, "video_info": None}
        try:
            video_id = self.extract_video_id(url)
            if video_id:
                result["valid"] = True
                result["video_id"] = video_id
                
                # Get video info for validation
                try:
                    video_info = self.get_video_info(video_id)
                    if "error" not in video_info:
                        result["video_info"] = {
                            "title": video_info.get("title", "Unknown"),
                            "author": video_info.get("author", "Unknown"),
                            "length": video_info.get("length", 0)
                        }
                except:
                    pass
            else:
                result["error"] = f"Could not extract video ID from: {url}"
        except Exception as e:
            result["error"] = str(e)
        return result
    
    def get_available_transcripts(self, video_id: str) -> List[Dict]:
        """Get list of available transcripts for a video"""
        try:
            transcript_list = self.transcript_api.list_transcripts(video_id)
            transcripts = []
            
            for transcript in transcript_list:
                transcripts.append({
                    "language": transcript.language,
                    "language_code": transcript.language_code,
                    "is_generated": transcript.is_generated,
                    "is_translatable": transcript.is_translatable
                })
            
            return transcripts
        except Exception as e:
            return []
