from deep_translator import GoogleTranslator
import asyncio
from typing import List, Dict, Optional
import logging
from concurrent.futures import ThreadPoolExecutor
import time

logger = logging.getLogger(__name__)

class TranslationService:
    def __init__(self):
        self.max_retries = 3
        self.rate_limit_delay = 0.1  # 100ms between requests
        
    async def translate_text(self, text: str, source_lang: str = 'en', target_lang: str = 'tr') -> str:
        """Translate text using Google Translate"""
        if not text.strip():
            return text
            
        for attempt in range(self.max_retries):
            try:
                # Use asyncio to run in thread pool
                loop = asyncio.get_event_loop()
                result = await loop.run_in_executor(
                    None, 
                    lambda: GoogleTranslator(source=source_lang, target=target_lang).translate(text)
                )
                
                # Rate limiting
                await asyncio.sleep(self.rate_limit_delay)
                
                return result
                
            except Exception as e:
                logger.warning(f"Translation attempt {attempt + 1} failed: {e}")
                if attempt == self.max_retries - 1:
                    logger.error(f"Translation failed after {self.max_retries} attempts: {e}")
                    return text  # Return original text if translation fails
                await asyncio.sleep(1 * (attempt + 1))  # Exponential backoff
        
        return text
    
    async def translate_subtitles(self, entries: List[Dict], source_lang: str = 'en', target_lang: str = 'tr') -> List[Dict]:
        """Translate a list of subtitle entries"""
        logger.info(f"Translating {len(entries)} subtitle entries")
        
        translated_entries = []
        batch_size = 5  # Process in batches to avoid rate limiting
        
        for i in range(0, len(entries), batch_size):
            batch = entries[i:i + batch_size]
            
            # Create translation tasks for the batch
            tasks = []
            for entry in batch:
                task = self.translate_text(entry['text'], source_lang, target_lang)
                tasks.append(task)
            
            # Execute batch translations
            translated_texts = await asyncio.gather(*tasks, return_exceptions=True)
            
            # Create translated entries
            for j, entry in enumerate(batch):
                translated_entry = entry.copy()
                
                if isinstance(translated_texts[j], Exception):
                    logger.error(f"Translation failed for entry {entry['index']}: {translated_texts[j]}")
                    translated_entry['text'] = entry['text']  # Keep original
                else:
                    translated_entry['text'] = translated_texts[j]
                
                translated_entries.append(translated_entry)
            
            # Progress logging
            logger.info(f"Translated {min(i + batch_size, len(entries))}/{len(entries)} entries")
        
        logger.info("Translation completed")
        return translated_entries
    
    async def detect_language(self, text: str) -> str:
        """Detect the language of given text"""
        try:
            # Simple detection - can be improved with a proper language detection library
            # For now, default to English
            return 'en'
        except Exception as e:
            logger.error(f"Language detection failed: {e}")
            return 'en'  # Default to English
    
    def get_supported_languages(self) -> Dict[str, str]:
        """Get supported languages by Google Translate"""
        return {
            'en': 'English',
            'tr': 'Turkish',
            'es': 'Spanish',
            'fr': 'French',
            'de': 'German',
            'it': 'Italian',
            'pt': 'Portuguese',
            'ru': 'Russian',
            'ja': 'Japanese',
            'ko': 'Korean',
            'zh': 'Chinese',
            'ar': 'Arabic',
            'hi': 'Hindi'
        }
    
    async def validate_translation(self, original: str, translated: str) -> bool:
        """Validate translation quality by back-translation"""
        try:
            # Translate back to original language
            back_translated = await self.translate_text(translated, 'tr', 'en')
            
            # Simple similarity check (can be improved with more sophisticated methods)
            original_words = set(original.lower().split())
            back_words = set(back_translated.lower().split())
            
            if len(original_words) == 0:
                return True
                
            overlap = len(original_words.intersection(back_words)) / len(original_words)
            return overlap > 0.3  # 30% word overlap threshold
            
        except Exception as e:
            logger.warning(f"Translation validation failed: {e}")
            return True  # Assume valid if validation fails