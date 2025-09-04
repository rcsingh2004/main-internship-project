from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from datetime import datetime
import os

REPORT_DIR = 'reports'
REPORT_PATH = os.path.join(REPORT_DIR, 'app_report.pdf')

os.makedirs(REPORT_DIR, exist_ok=True)

styles = getSampleStyleSheet()
styles['Title'].textColor = colors.HexColor('#111111')
styles['Heading1'].textColor = colors.HexColor('#111111')
styles['Heading2'].textColor = colors.HexColor('#111111')
styles['Normal'].textColor = colors.HexColor('#111111')

content = []

def add_title(text):
    content.append(Paragraph(text, styles['Title']))
    content.append(Spacer(1, 12))

def add_heading(text):
    content.append(Paragraph(text, styles['Heading2']))
    content.append(Spacer(1, 8))

def add_paragraph(text):
    content.append(Paragraph(text, styles['Normal']))
    content.append(Spacer(1, 6))

def add_table(data, col_widths=None):
    table = Table(data, colWidths=col_widths)
    table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#f3f4f6')),
        ('TEXTCOLOR', (0,0), (-1,0), colors.HexColor('#111827')),
        ('ALIGN', (0,0), (-1,-1), 'LEFT'),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('BOTTOMPADDING', (0,0), (-1,0), 8),
        ('BACKGROUND', (0,1), (-1,-1), colors.white),
        ('GRID', (0,0), (-1,-1), 0.25, colors.HexColor('#e5e7eb')),
    ]))
    content.append(table)
    content.append(Spacer(1, 12))

add_title('AI Content Summarizer & Chat Platform - Technical Report')
add_paragraph(f'Generated on: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}')

add_heading('Overview')
add_paragraph('This document describes the architecture, features, dependencies, and configuration of the AI Content Summarizer & Chat Platform built with Streamlit, Google Gemini API, YouTube transcript extraction, and PDF processing.')

add_heading('Key Features')
features = [
    '- PDF upload and text extraction (PyPDF2)',
    '- YouTube URL validation and transcript extraction',
    '- AI-powered summarization, key points, question generation, sentiment analysis (Gemini)',
    '- Multi-chat sessions with isolated context and history',
    '- Environment-based configuration with .env',
]
add_paragraph('<br/>'.join(features))

add_heading('Architecture')
add_table([
    ['Module', 'Purpose'],
    ['app.py', 'Streamlit UI, session management, orchestration'],
    ['src/modules/pdf_processor.py', 'PDF extraction'],
    ['src/modules/youtube_extractor.py', 'YouTube ID parsing and transcripts'],
    ['src/modules/gemini_client.py', 'Google Gemini API client'],
    ['src/modules/chat_manager.py', 'Chat history and response management'],
    ['src/config/settings.py', 'App settings and defaults'],
    ['src/utils/helpers.py', 'Utilities and environment loading'],
])

add_heading('Configuration (.env)')
add_table([
    ['Variable', 'Description', 'Example'],
    ['GOOGLE_API_KEY', 'Google Gemini API key', 'AIza...'],
    ['DEFAULT_MODEL', 'Gemini model', 'gemini-1.5-flash'],
], col_widths=[120, 260, 150])

add_heading('Dependencies (requirements.txt)')
deps = [
    'streamlit',
    'google-generativeai',
    'PyPDF2',
    'youtube-transcript-api',
    'python-dotenv',
    'requests',
    'pytube',
    'langchain',
    'langchain-google-genai',
]
add_paragraph('<br/>'.join(deps))

add_heading('Notable UI Customizations')
add_paragraph('Custom CSS in assets/css/style.css enforces a dark theme with white text globally, improves visibility, and styles inputs, buttons, metrics, and the welcome section.')

add_heading('Usage')
add_paragraph('Run the app with: streamlit run app.py. The app provides a sidebar for chat session management and content sources for PDFs and YouTube. Each chat maintains isolated context.')

add_heading('Limitations & Notes')
add_paragraph('YouTube transcripts depend on availability; for restricted/unavailable videos the extractor falls back to metadata. Ensure the GOOGLE_API_KEY is set in .env.')

# Build PDF
SimpleDocTemplate(REPORT_PATH, pagesize=A4).build(content)
print(REPORT_PATH)
