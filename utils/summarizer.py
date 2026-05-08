"""
Text summarization module using extractive summarization methods.
Generates chapter-wise summaries from input text.
"""

import re
import logging
from nltk.tokenize import sent_tokenize, word_tokenize
from nltk.corpus import stopwords
from collections import Counter
import nltk

# Download required NLTK data
try:
    nltk.data.find('tokenizers/punkt')
except LookupError:
    nltk.download('punkt')

try:
    nltk.data.find('corpora/stopwords')
except LookupError:
    nltk.download('stopwords')

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class Summarizer:
    """Generate summaries from text using NLP techniques"""
    
    def __init__(self, language='english', summary_ratio=0.3):
        """Initialize summarizer"""
        self.language = language
        self.summary_ratio = summary_ratio
        try:
            self.stop_words = set(stopwords.words(language))
        except:
            self.stop_words = set(stopwords.words('english'))
    
    @staticmethod
    def split_into_chapters(text):
        """Split text into chapters based on common patterns"""
        chapters = []
        
        # Common chapter patterns
        chapter_patterns = [
            r'(?:^|\n)(?:Chapter|CHAPTER)\s+(\d+)[:\-\s]*(.*?)(?=(?:Chapter|CHAPTER)\s+\d+|$)',
            r'(?:^|\n)(?:Section|SECTION)\s+(\d+)[:\-\s]*(.*?)(?=(?:Section|SECTION)\s+\d+|$)',
            r'(?:^|\n)(#{1,3})\s*(.*?)(?=^#{1,3}\s|$)',
        ]
        
        # Try to find chapters using patterns
        text_with_markers = f"\n{text}"
        
        for pattern in chapter_patterns:
            matches = re.finditer(pattern, text_with_markers, re.MULTILINE | re.DOTALL)
            for match in matches:
                if len(match.groups()) >= 2:
                    title = match.group(2).strip()[:100]
                    content = match.group(0).strip()
                    if len(content) > 50:
                        chapters.append({
                            'title': title or 'Section',
                            'content': content
                        })
        
        # If no chapters found, split by paragraphs
        if not chapters:
            paragraphs = [p.strip() for p in text.split('\n\n') if p.strip()]
            
            if len(paragraphs) > 5:
                chapter_size = len(paragraphs) // 4
                for i in range(0, len(paragraphs), chapter_size):
                    chapter_text = '\n\n'.join(paragraphs[i:i + chapter_size])
                    if chapter_text.strip():
                        chapters.append({
                            'title': f'Section {len(chapters) + 1}',
                            'content': chapter_text
                        })
            else:
                chapters.append({
                    'title': 'Content',
                    'content': text
                })
        
        return chapters[:10]  # Limit to 10 chapters
    
    def _calculate_word_frequencies(self, text):
        """Calculate word frequencies for scoring"""
        words = word_tokenize(text.lower())
        words = [w for w in words if w.isalnum()]
        
        # Remove stopwords
        words = [w for w in words if w not in self.stop_words]
        
        # Calculate frequencies
        word_freq = Counter(words)
        
        # Normalize
        max_freq = max(word_freq.values()) if word_freq else 1
        word_freq = {word: freq / max_freq for word, freq in word_freq.items()}
        
        return word_freq
    
    def _score_sentences(self, sentences, word_freq):
        """Score sentences based on word frequencies"""
        scored_sentences = []
        
        for sentence in sentences:
            words = word_tokenize(sentence.lower())
            words = [w for w in words if w.isalnum()]
            
            score = sum(word_freq.get(word, 0) for word in words)
            scored_sentences.append((sentence, score))
        
        return scored_sentences
    
    def summarize(self, text, ratio=None):
        """Generate summary using extractive summarization"""
        if not text or len(text.strip()) < 100:
            return text
        
        ratio = ratio or self.summary_ratio
        
        # Tokenize into sentences
        sentences = sent_tokenize(text)
        
        if len(sentences) < 3:
            return text
        
        # Calculate word frequencies
        word_freq = self._calculate_word_frequencies(text)
        
        # Score sentences
        scored_sentences = self._score_sentences(sentences, word_freq)
        
        # Select top sentences
        num_sentences = max(1, int(len(sentences) * ratio))
        top_sentences = sorted(scored_sentences, key=lambda x: x[1], reverse=True)[:num_sentences]
        
        # Sort selected sentences by original order
        top_sentences_ordered = sorted(top_sentences, key=lambda x: sentences.index(x[0]))
        
        # Create summary
        summary = ' '.join([sent[0] for sent in top_sentences_ordered])
        
        logger.info(f"Generated summary: {len(summary)} characters from {len(text)} characters")
        return summary
    
    def summarize_chapter_wise(self, text, num_chapters=None):
        """Generate chapter-wise summaries"""
        try:
            chapters = self.split_into_chapters(text)
            
            summaries = {}
            for chapter in chapters:
                chapter_title = chapter['title']
                chapter_text = chapter['content']
                
                # Generate summary for this chapter
                summary = self.summarize(chapter_text, ratio=0.4)
                
                summaries[chapter_title] = {
                    'summary': summary,
                    'original_length': len(chapter_text),
                    'summary_length': len(summary),
                    'compression_ratio': len(summary) / len(chapter_text) if chapter_text else 0
                }
            
            logger.info(f"Generated {len(summaries)} chapter summaries")
            return summaries
        
        except Exception as e:
            logger.error(f"Error in chapter-wise summarization: {str(e)}")
            return {'error': str(e)}
    
    def get_key_sentences(self, text, num_sentences=5):
        """Extract key sentences from text"""
        try:
            sentences = sent_tokenize(text)
            
            if len(sentences) <= num_sentences:
                return sentences
            
            word_freq = self._calculate_word_frequencies(text)
            scored_sentences = self._score_sentences(sentences, word_freq)
            
            # Get top sentences and maintain order
            top_sentences = sorted(scored_sentences, key=lambda x: x[1], reverse=True)[:num_sentences]
            top_sentences_ordered = sorted(top_sentences, key=lambda x: sentences.index(x[0]))
            
            return [sent[0] for sent in top_sentences_ordered]
        
        except Exception as e:
            logger.error(f"Error extracting key sentences: {str(e)}")
            return []


def generate_summary(text, summary_type='full', ratio=0.3):
    """Convenience function to generate summary"""
    summarizer = Summarizer(summary_ratio=ratio)
    
    if summary_type == 'chapter':
        return summarizer.summarize_chapter_wise(text)
    elif summary_type == 'key_sentences':
        return summarizer.get_key_sentences(text)
    else:
        return summarizer.summarize(text, ratio=ratio)