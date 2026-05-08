# AI Study Notes Generator

A modern web application that automatically generates smart study notes, summaries, keywords, and quiz questions from your study materials using Python and Flask.

## Features

✨ **Core Functionalities**
- Upload study files (PDF, TXT, DOCX)
- Automatic text extraction from documents
- Generate concise summaries
- Extract important keywords and topics
- Generate multiple-choice questions (MCQs)
- Download notes as TXT or PDF
- Dark/Light theme support
- Loading animations
- Local database storage

📊 **Additional Features**
- Word count and reading time estimation
- Basic plagiarism detection
- Progress bar during processing
- User history section
- Search functionality in notes
- Responsive mobile and desktop UI
- Text complexity scoring
- Vocabulary analysis

## Tech Stack

- **Backend**: Flask, Python
- **Database**: SQLite with SQLAlchemy ORM
- **NLP**: NLTK, spaCy, Gensim, Transformers
- **File Processing**: PyPDF2, python-docx, pdfplumber
- **Frontend**: HTML5, CSS3, Bootstrap 5, Jinja2
- **Export**: ReportLab for PDF generation
- **Styling**: Glassmorphism, Gradient themes, Animations

## Project Structure

```
ai-study-notes-generator/
│
├── app.py                 # Main Flask application
├── requirements.txt       # Python dependencies
├── database.db           # SQLite database
├── README.md             # This file
├── .env                  # Environment variables
│
├── uploads/              # Uploaded study materials
├── generated_notes/      # Generated notes
├── temp/                 # Temporary processing files
│
├── static/
│   ├── css/
│   │   ├── style.css     # Main stylesheet
│   │   └── theme.css     # Theme variables
│   ├── js/
│   │   ├── main.js       # Main JavaScript
│   │   ├��─ upload.js     # Upload handling
│   │   └── utils.js      # Utility functions
│   └── images/
│       └── favicon.ico
│
├── templates/
│   ├── layout.html       # Base template
│   ├── index.html        # Home page
│   ├── result.html       # Results page
│   ├── history.html      # User history
│   ├── about.html        # About page
│   └── error.html        # Error page
│
└── utils/
    ├── __init__.py
    ├── file_handler.py       # File upload and extraction
    ├── summarizer.py         # Text summarization
    ├── keyword_extractor.py  # Keyword extraction
    ├── mcq_generator.py      # MCQ generation
    └── analytics.py          # Analytics utilities
```

## Installation & Setup

### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)
- Git

### Step-by-Step Setup

1. **Clone the Repository**
   ```bash
   git clone https://github.com/ayaan1612/ai-study-notes-generator.git
   cd ai-study-notes-generator
   ```

2. **Create Virtual Environment**
   ```bash
   # On Windows
   python -m venv venv
   venv\Scripts\activate

   # On macOS/Linux
   python3 -m venv venv
   source venv/bin/activate
   ```

3. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Download NLP Models** (Required for first run)
   ```bash
   python -c "import nltk; nltk.download('punkt'); nltk.download('stopwords'); nltk.download('averaged_perceptron_tagger')"
   python -m spacy download en_core_web_sm
   ```

5. **Create Necessary Directories**
   ```bash
   mkdir uploads generated_notes temp
   ```

6. **Run the Application**
   ```bash
   python app.py
   ```

7. **Open in Browser**
   - Navigate to `http://localhost:5000`
   - Start uploading your study materials!

## Usage Guide

### Upload Study Material
1. Click on the upload section on the home page
2. Select a PDF, DOCX, or TXT file (Max 20MB)
3. Click "Generate Notes"
4. Wait for processing to complete

### View Generated Notes
- **Summary**: Chapter-wise concise summaries
- **Keywords**: Important topics extracted
- **MCQs**: Multiple-choice questions with options
- **Analytics**: Word count, reading time, plagiarism percentage

### Download Notes
- Click "Download as PDF" or "Download as TXT"
- Notes are saved to your device

### View History
- Click "History" to see all previous uploads
- Re-download notes from history
- Delete old notes

## Configuration

Create a `.env` file in the project root:

```env
FLASK_ENV=development
FLASK_DEBUG=True
SECRET_KEY=your-secret-key-here
MAX_CONTENT_LENGTH=20971520
DATABASE_URL=sqlite:///database.db
UPLOAD_FOLDER=uploads
GENERATED_FOLDER=generated_notes
```

## API Endpoints

### Upload & Process
- **POST** `/api/upload` - Upload file and generate notes

### Retrieve
- **GET** `/` - Home page
- **GET** `/result/<id>` - View generated notes
- **GET** `/history` - View user history
- **GET** `/about` - About page
- **GET** `/api/notes` - Get all notes (JSON)
- **GET** `/api/note/<id>` - Get specific note (JSON)

### Download
- **GET** `/download/<id>?format=pdf` - Download as PDF
- **GET** `/download/<id>?format=txt` - Download as TXT

### Search & Delete
- **GET** `/api/search?q=query` - Search notes
- **DELETE** `/api/delete/<id>` - Delete note

## NLP Features Explanation

### Summarization
Uses **Gensim** extractive summarization combined with TF-IDF scoring to create concise chapter-wise summaries while preserving key information.

### Keyword Extraction
Combines **TF-IDF** scoring and **spaCy** NER (Named Entity Recognition) to extract important topics, entities, and keywords from the text.

### MCQ Generation
Leverages **NLTK** sentence tokenization and POS tagging to generate relevant multiple-choice questions from the text with plausible distractors.

### Plagiarism Checker
Basic implementation comparing n-grams against a corpus of common phrases and checking for duplicate content.

### Analytics
- **Word Count**: Total words in document
- **Reading Time**: Estimated time in minutes (at 200 WPM)
- **Text Complexity**: Score from 1-10 based on sentence length
- **Vocabulary Richness**: Unique words vs total words ratio

## Browser Compatibility

- Chrome/Edge 90+
- Firefox 88+
- Safari 14+
- Mobile browsers (iOS Safari, Chrome Mobile)

## Performance Metrics

- **Small files** (< 100 KB): ~5-10 seconds
- **Medium files** (100 KB - 1 MB): ~15-30 seconds
- **Large files** (1-20 MB): ~1-3 minutes

## Troubleshooting

### Port Already in Use
```bash
# Change port in app.py (last line)
if __name__ == '__main__':
    app.run(debug=True, port=5001)
```

### Model Download Errors
```bash
# Manually download spacy model
python -m spacy download en_core_web_sm

# Download NLTK data
python -m nltk.downloader punkt stopwords averaged_perceptron_tagger
```

### File Upload Issues
- Check file size (Max 20MB)
- Verify file format (PDF, DOCX, TXT only)
- Ensure `uploads/` folder has write permissions

### Database Issues
```bash
# Reset database (will delete all records)
rm database.db
python app.py
```

## Future Enhancements

- [ ] Support for audio/video content
- [ ] Advanced plagiarism detection API integration
- [ ] Real-time collaborative notes
- [ ] AI-powered study plan generation
- [ ] Speech-to-text for note creation
- [ ] Integration with popular learning platforms
- [ ] Advanced caching for better performance
- [ ] User authentication system
- [ ] Premium features tier
- [ ] Multi-language support

## Contributing

Contributions are welcome! Please follow these steps:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License - see LICENSE file for details.

## Author

**Ayaan** - [GitHub Profile](https://github.com/ayaan1612)

## Support

For issues, suggestions, or questions:
1. Open an Issue on GitHub
2. Check existing documentation
3. Review FAQ section below

## FAQ

**Q: Can I upload multiple files at once?**
A: Current version supports single file upload. You can upload files sequentially.

**Q: What's the file size limit?**
A: Maximum file size is 20MB. Larger files can be split.

**Q: Does it support languages other than English?**
A: Currently optimized for English. Multi-language support coming soon.

**Q: Where are my notes stored?**
A: Notes are stored in SQLite database (`database.db`) and locally in `generated_notes/` folder.

**Q: Can I export my history?**
A: Yes, you can download notes individually or use the history export feature.

**Q: Is my data safe?**
A: All data is stored locally on your machine. No data is sent to external servers.

**Q: Can I run this on a server?**
A: Yes! Change `debug=False` and configure proper SECRET_KEY in app.py for production use.

---

**Made with ❤️ for students and learners everywhere**

*Last Updated: 2026-05-08*