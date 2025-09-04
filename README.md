# AI-Powered Content Summarizer & Chat Platform

A comprehensive Streamlit application that leverages Google Gemini AI to provide intelligent content summarization and chat functionality. The platform supports PDF document processing and YouTube video transcript extraction.

## Features

- **PDF Processing**: Upload and extract text from PDF documents
- **YouTube Integration**: Extract transcripts from YouTube videos
- **AI-Powered Summarization**: Generate intelligent summaries using Google Gemini
- **Interactive Chat**: Chat with AI about uploaded content or general topics
- **Key Points Extraction**: Automatically identify and extract key points
- **Question Generation**: Generate relevant questions based on content
- **Conversation History**: Maintain chat history throughout the session
- **Modern UI**: Clean, responsive interface with custom styling

## Prerequisites

- Python 3.8 or higher
- Google Gemini API key
- Internet connection for YouTube transcript extraction

## Installation

1. **Clone or download the project**
   ```bash
   git clone <repository-url>
   cd ai-content-summarizer
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables**
   - Copy `.env.template` to `.env`
   - Add your Google Gemini API key:
   ```
   GOOGLE_API_KEY=your_google_gemini_api_key_here
   ```

4. **Get Google Gemini API Key**
   - Visit [Google AI Studio](https://makersuite.google.com/app/apikey)
   - Create a new API key
   - Copy the key to your `.env` file

## Usage

1. **Start the application**
   ```bash
   streamlit run app.py
   ```

2. **Upload Content**
   - **PDF Files**: Use the sidebar to upload PDF documents
   - **YouTube Videos**: Enter YouTube URLs to extract transcripts

3. **Interact with AI**
   - Use the chat interface to ask questions about uploaded content
   - Generate summaries, key points, and questions using quick actions
   - Maintain conversation history throughout your session

## Project Structure

```
ai-content-summarizer/
 app.py                          # Main Streamlit application
 requirements.txt                # Python dependencies
 .env.template                   # Environment variables template
 README.md                       # Project documentation
 src/
    modules/
       __init__.py
       pdf_processor.py        # PDF text extraction
       youtube_extractor.py    # YouTube transcript extraction
       gemini_client.py        # Google Gemini API integration
       chat_manager.py         # Chat conversation management
    utils/
       __init__.py
       helpers.py              # Utility functions
    config/
        __init__.py
        settings.py             # Application configuration
 assets/
    css/
        style.css               # Custom styling
 uploads/                        # Temporary file storage
 temp/                          # Temporary data storage
```

## Configuration

The application can be configured through environment variables in the `.env` file:

- `GOOGLE_API_KEY`: Your Google Gemini API key (required)
- `APP_NAME`: Application name
- `APP_VERSION`: Application version
- `DEBUG`: Enable debug mode
- `MAX_FILE_SIZE_MB`: Maximum file size for uploads
- `ALLOWED_FILE_TYPES`: Comma-separated list of allowed file types
- `YOUTUBE_MAX_DURATION_MINUTES`: Maximum YouTube video duration
- `MAX_CHAT_HISTORY`: Maximum number of messages to keep in history
- `DEFAULT_MODEL`: Default Gemini model to use

## API Usage

### PDF Processing
```python
from src.modules.pdf_processor import PDFProcessor

processor = PDFProcessor()
content = processor.extract_text(uploaded_file)
```

### YouTube Extraction
```python
from src.modules.youtube_extractor import YouTubeExtractor

extractor = YouTubeExtractor()
transcript = extractor.extract_transcript(youtube_url)
```

### Gemini Integration
```python
from src.modules.gemini_client import GeminiClient

client = GeminiClient()
summary = client.summarize_text(content)
```

## Troubleshooting

### Common Issues

1. **API Key Error**
   - Ensure your Google Gemini API key is correctly set in the `.env` file
   - Verify the API key is valid and has proper permissions

2. **PDF Processing Issues**
   - Ensure the PDF is not password-protected
   - Check that the PDF contains extractable text (not just images)

3. **YouTube Transcript Issues**
   - Not all YouTube videos have transcripts available
   - Some videos may have transcripts in languages other than English

4. **Import Errors**
   - Ensure all dependencies are installed: `pip install -r requirements.txt`
   - Check that Python path includes the project directory

### Dependencies

- `streamlit`: Web application framework
- `google-generativeai`: Google Gemini AI integration
- `PyPDF2`: PDF text extraction
- `youtube-transcript-api`: YouTube transcript extraction
- `python-dotenv`: Environment variable management
- `requests`: HTTP requests
- `pytube`: YouTube video information
- `langchain`: AI framework utilities

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Support

For support and questions:
- Create an issue in the repository
- Check the troubleshooting section
- Review the documentation

## Future Enhancements

- Support for additional file formats (DOCX, TXT, etc.)
- Multi-language support
- Advanced AI features (sentiment analysis, translation)
- Export functionality for summaries and conversations
- User authentication and data persistence
- Batch processing capabilities
