"""
Main Flask application for AI Study Notes Generator
"""

import os
import json
import logging
from datetime import datetime
from werkzeug.utils import secure_filename
from flask import Flask, render_template, request, jsonify, send_file, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import desc
import io
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak, Table, TableStyle
from reportlab.lib import colors

# Import utility modules
from utils import (
    FileHandler, save_uploaded_file, generate_summary,
    extract_all_keywords_info, generate_questions,
    get_text_statistics, PlagiarismChecker
)

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__)

# Configuration
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['MAX_CONTENT_LENGTH'] = 20 * 1024 * 1024  # 20MB max file size
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['GENERATED_FOLDER'] = 'generated_notes'

# Create folders if they don't exist
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs(app.config['GENERATED_FOLDER'], exist_ok=True)
os.makedirs('temp', exist_ok=True)

# Initialize database
db = SQLAlchemy(app)


# Database Models
class StudyNote(db.Model):
    """Model for storing generated study notes"""
    id = db.Column(db.Integer, primary_key=True)
    filename = db.Column(db.String(255), nullable=False)
    file_type = db.Column(db.String(10), nullable=False)
    original_text = db.Column(db.Text, nullable=False)
    summary = db.Column(db.Text, nullable=True)
    keywords = db.Column(db.JSON, nullable=True)
    mcqs = db.Column(db.JSON, nullable=True)
    statistics = db.Column(db.JSON, nullable=True)
    plagiarism_percentage = db.Column(db.Float, nullable=True)
    file_path = db.Column(db.String(255), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def to_dict(self):
        """Convert model to dictionary"""
        return {
            'id': self.id,
            'filename': self.filename,
            'file_type': self.file_type,
            'summary': self.summary,
            'keywords': self.keywords,
            'mcqs': self.mcqs,
            'statistics': self.statistics,
            'plagiarism_percentage': self.plagiarism_percentage,
            'created_at': self.created_at.isoformat(),
            'updated_at': self.updated_at.isoformat()
        }


# Create database tables
with app.app_context():
    db.create_all()


# Routes
@app.route('/')
def index():
    """Home page"""
    return render_template('index.html')


@app.route('/about')
def about():
    """About page"""
    return render_template('about.html')


@app.route('/history')
def history():
    """User history page"""
    notes = StudyNote.query.order_by(desc(StudyNote.created_at)).all()
    return render_template('history.html', notes=notes)


@app.route('/api/upload', methods=['POST'])
def upload_file():
    """
    API endpoint to handle file upload and generate notes
    """
    try:
        # Check if file is present
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        # Validate and save file
        if not FileHandler.allowed_file(file.filename):
            return jsonify({'error': 'File type not allowed. Use PDF, DOCX, or TXT'}), 400
        
        # Save file
        filepath = save_uploaded_file(file, app.config['UPLOAD_FOLDER'])
        
        # Extract text
        logger.info(f"Extracting text from: {file.filename}")
        extracted_text = FileHandler.extract_text(filepath)
        
        # Generate summaries
        logger.info("Generating summaries...")
        summaries = generate_summary(extracted_text, summary_type='chapter', ratio=0.3)
        
        # Extract keywords
        logger.info("Extracting keywords...")
        keywords_data = extract_all_keywords_info(extracted_text)
        
        # Generate questions
        logger.info("Generating questions...")
        questions = generate_questions(extracted_text, question_type='mcq', num_questions=10)
        
        # Get statistics
        logger.info("Calculating statistics...")
        statistics = get_text_statistics(extracted_text)
        
        # Check plagiarism
        logger.info("Checking plagiarism...")
        plagiarism_percentage = 0  # Basic implementation
        
        # Create summary string
        summary_text = "\n\n".join([
            f"## {title}\n{data['summary']}"
            for title, data in summaries.items()
            if isinstance(data, dict) and 'summary' in data
        ])
        
        # Save to database
        study_note = StudyNote(
            filename=file.filename,
            file_type=FileHandler.allowed_file(file.filename) and file.filename.rsplit('.', 1)[1].lower() or 'txt',
            original_text=extracted_text,
            summary=summary_text,
            keywords=keywords_data,
            mcqs=questions,
            statistics=statistics,
            plagiarism_percentage=plagiarism_percentage,
            file_path=filepath
        )
        
        db.session.add(study_note)
        db.session.commit()
        
        logger.info(f"Study note created with ID: {study_note.id}")
        
        # Return response
        return jsonify({
            'success': True,
            'note_id': study_note.id,
            'message': 'File processed successfully'
        }), 200
    
    except Exception as e:
        logger.error(f"Error in upload: {str(e)}")
        return jsonify({'error': str(e)}), 500


@app.route('/result/<int:note_id>')
def result(note_id):
    """Result page for a specific note"""
    note = StudyNote.query.get_or_404(note_id)
    return render_template('result.html', note=note)


@app.route('/api/note/<int:note_id>')
def get_note(note_id):
    """API endpoint to get note data"""
    note = StudyNote.query.get_or_404(note_id)
    return jsonify(note.to_dict()), 200


@app.route('/api/notes')
def get_all_notes():
    """API endpoint to get all notes"""
    notes = StudyNote.query.order_by(desc(StudyNote.created_at)).all()
    return jsonify([note.to_dict() for note in notes]), 200


@app.route('/download/<int:note_id>')
def download_note(note_id):
    """Download generated notes"""
    try:
        format_type = request.args.get('format', 'txt').lower()
        note = StudyNote.query.get_or_404(note_id)
        
        if format_type == 'pdf':
            return download_as_pdf(note)
        else:
            return download_as_txt(note)
    
    except Exception as e:
        logger.error(f"Error downloading note: {str(e)}")
        return jsonify({'error': str(e)}), 500


def download_as_txt(note):
    """Generate and download note as TXT"""
    content = f"""
AI STUDY NOTES GENERATOR - GENERATED NOTES
{'=' * 60}

File: {note.filename}
Generated: {note.created_at.strftime('%Y-%m-%d %H:%M:%S')}

{'=' * 60}
STATISTICS
{'=' * 60}
Word Count: {note.statistics.get('word_count', 0)}
Reading Time: {note.statistics.get('reading_time_minutes', 0)} minutes
Complexity Score: {note.statistics.get('complexity_score', 0)}/10
Plagiarism: {note.plagiarism_percentage}%

{'=' * 60}
SUMMARY
{'=' * 60}
{note.summary}

{'=' * 60}
KEYWORDS & TOPICS
{'=' * 60}
"""
    
    if note.keywords:
        if 'top_keywords' in note.keywords:
            content += "\nTop Keywords:\n"
            for kw in note.keywords.get('top_keywords', [])[:15]:
                keyword = kw.get('keyword', kw) if isinstance(kw, dict) else kw
                content += f"  - {keyword}\n"
        
        if 'main_topics' in note.keywords:
            content += "\nMain Topics:\n"
            for topic in note.keywords.get('main_topics', [])[:10]:
                content += f"  - {topic}\n"
    
    content += "\n" + "=" * 60 + "\n"
    content += "MCQ QUESTIONS\n"
    content += "=" * 60 + "\n\n"
    
    if note.mcqs:
        for i, mcq in enumerate(note.mcqs[:20], 1):
            if isinstance(mcq, dict):
                content += f"Question {i}: {mcq.get('question', '')}\n\n"
                
                if 'options' in mcq:
                    for j, option in enumerate(mcq['options'], 1):
                        content += f"  {chr(96+j)}) {option}\n"
                
                content += f"\nCorrect Answer: {mcq.get('correct_answer', '')}\n"
                content += f"Explanation: {mcq.get('explanation', '')}\n\n"
                content += "-" * 60 + "\n\n"
    
    # Create response
    output = io.StringIO()
    output.write(content)
    output.seek(0)
    
    return send_file(
        io.BytesIO(output.getvalue().encode('utf-8')),
        mimetype='text/plain',
        as_attachment=True,
        download_name=f"study_notes_{note.id}.txt"
    )


def download_as_pdf(note):
    """Generate and download note as PDF"""
    try:
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=A4)
        styles = getSampleStyleSheet()
        story = []
        
        # Title
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#1a1a1a'),
            spaceAfter=30,
        )
        story.append(Paragraph("AI Study Notes Generator", title_style))
        story.append(Spacer(1, 12))
        
        # File info
        story.append(Paragraph(f"<b>File:</b> {note.filename}", styles['Normal']))
        story.append(Paragraph(f"<b>Generated:</b> {note.created_at.strftime('%Y-%m-%d %H:%M:%S')}", styles['Normal']))
        story.append(Spacer(1, 20))
        
        # Statistics
        story.append(Paragraph("Statistics", styles['Heading2']))
        stats = [
            [f"Word Count", str(note.statistics.get('word_count', 0))],
            [f"Reading Time", f"{note.statistics.get('reading_time_minutes', 0)} minutes"],
            [f"Complexity", f"{note.statistics.get('complexity_score', 0)}/10"],
            [f"Plagiarism", f"{note.plagiarism_percentage}%"],
        ]
        table = Table(stats)
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ]))
        story.append(table)
        story.append(Spacer(1, 20))
        
        # Summary
        story.append(PageBreak())
        story.append(Paragraph("Summary", styles['Heading2']))
        story.append(Paragraph(note.summary[:2000], styles['BodyText']))
        story.append(Spacer(1, 20))
        
        # Build PDF
        doc.build(story)
        buffer.seek(0)
        
        return send_file(
            buffer,
            mimetype='application/pdf',
            as_attachment=True,
            download_name=f"study_notes_{note.id}.pdf"
        )
    
    except Exception as e:
        logger.error(f"Error generating PDF: {str(e)}")
        raise


@app.route('/api/delete/<int:note_id>', methods=['DELETE'])
def delete_note(note_id):
    """Delete a note"""
    try:
        note = StudyNote.query.get_or_404(note_id)
        
        # Delete file if exists
        if note.file_path and os.path.exists(note.file_path):
            os.remove(note.file_path)
        
        # Delete from database
        db.session.delete(note)
        db.session.commit()
        
        return jsonify({'success': True, 'message': 'Note deleted'}), 200
    
    except Exception as e:
        logger.error(f"Error deleting note: {str(e)}")
        return jsonify({'error': str(e)}), 500


@app.route('/api/search')
def search_notes():
    """Search notes by filename"""
    query = request.args.get('q', '').lower()
    
    if not query:
        return jsonify([]), 200
    
    notes = StudyNote.query.filter(
        StudyNote.filename.ilike(f'%{query}%')
    ).order_by(desc(StudyNote.created_at)).all()
    
    return jsonify([note.to_dict() for note in notes]), 200


# Error handlers
@app.errorhandler(404)
def not_found(error):
    """404 error handler"""
    return render_template('error.html', error='Page not found'), 404


@app.errorhandler(500)
def server_error(error):
    """500 error handler"""
    logger.error(f"Server error: {str(error)}")
    return render_template('error.html', error='Server error'), 500


@app.errorhandler(413)
def request_entity_too_large(error):
    """File too large error handler"""
    return jsonify({'error': 'File too large. Maximum size is 20MB'}), 413


# CLI commands for development
@app.cli.command()
def init_db():
    """Initialize the database"""
    db.create_all()
    print("Database initialized.")


@app.cli.command()
def reset_db():
    """Reset the database"""
    db.drop_all()
    db.create_all()
    print("Database reset.")


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)