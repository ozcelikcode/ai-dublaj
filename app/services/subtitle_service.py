import re
import os
from pathlib import Path
from typing import List, Dict, Optional, Tuple
import logging

logger = logging.getLogger(__name__)

class SubtitleService:
    def __init__(self):
        self.temp_dir = Path("uploads")
        self.temp_dir.mkdir(exist_ok=True)
    
    def parse_srt(self, srt_content: str) -> List[Dict]:
        """Parse SRT format and return list of subtitle entries"""
        entries = []
        blocks = srt_content.strip().split('\n\n')
        
        for block in blocks:
            if not block.strip():
                continue
                
            lines = block.split('\n')
            if len(lines) < 3:
                continue
                
            try:
                index = int(lines[0])
                time_line = lines[1]
                text = ' '.join(lines[2:])
                
                start_time, end_time = self._parse_time_line(time_line)
                
                entries.append({
                    'index': index,
                    'start_time': start_time,
                    'end_time': end_time,
                    'text': text.strip(),
                    'duration': end_time - start_time
                })
            except Exception as e:
                logger.warning(f"Error parsing subtitle block: {block}, error: {e}")
                continue
                
        return entries
    
    def _parse_time_line(self, time_line: str) -> Tuple[float, float]:
        """Parse time line like '00:00:01,234 --> 00:00:04,567'"""
        match = re.match(r'(\d{2}):(\d{2}):(\d{2}),(\d{3})\s*-->\s*(\d{2}):(\d{2}):(\d{2}),(\d{3})', time_line)
        if not match:
            raise ValueError(f"Invalid time format: {time_line}")
        
        h1, m1, s1, ms1 = map(int, match.groups()[:4])
        h2, m2, s2, ms2 = map(int, match.groups()[4:])
        
        start_time = h1 * 3600 + m1 * 60 + s1 + ms1 / 1000
        end_time = h2 * 3600 + m2 * 60 + s2 + ms2 / 1000
        
        return start_time, end_time
    
    def format_time(self, seconds: float) -> str:
        """Convert seconds to SRT time format"""
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        milliseconds = int((seconds % 1) * 1000)
        
        return f"{hours:02d}:{minutes:02d}:{secs:02d},{milliseconds:03d}"
    
    def create_srt(self, entries: List[Dict]) -> str:
        """Create SRT content from entries"""
        srt_content = ""
        
        for i, entry in enumerate(entries, 1):
            start_time = self.format_time(entry['start_time'])
            end_time = self.format_time(entry['end_time'])
            
            srt_content += f"{i}\n"
            srt_content += f"{start_time} --> {end_time}\n"
            srt_content += f"{entry['text']}\n\n"
        
        return srt_content.strip()
    
    def load_subtitle_file(self, file_path: str) -> List[Dict]:
        """Load subtitle file and return parsed entries"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
            
            return self.parse_srt(content)
        except Exception as e:
            logger.error(f"Error loading subtitle file: {e}")
            raise Exception(f"Altyazı dosyası yüklenemedi: {e}")
    
    def save_subtitle_file(self, entries: List[Dict], output_path: str):
        """Save subtitle entries to file"""
        try:
            srt_content = self.create_srt(entries)
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(srt_content)
            logger.info(f"Subtitle file saved: {output_path}")
        except Exception as e:
            logger.error(f"Error saving subtitle file: {e}")
            raise Exception(f"Altyazı dosyası kaydedilemedi: {e}")
    
    def clean_subtitles(self, entries: List[Dict]) -> List[Dict]:
        """Clean and preprocess subtitle text"""
        cleaned_entries = []
        
        for entry in entries:
            # Remove HTML tags
            text = re.sub(r'<[^>]+>', '', entry['text'])
            # Remove multiple spaces
            text = re.sub(r'\s+', ' ', text)
            # Remove music notes and special characters
            text = re.sub(r'[♪♫]', '', text)
            # Strip whitespace
            text = text.strip()
            
            if text:  # Only keep non-empty entries
                cleaned_entry = entry.copy()
                cleaned_entry['text'] = text
                cleaned_entries.append(cleaned_entry)
        
        return cleaned_entries
    
    def merge_short_subtitles(self, entries: List[Dict], min_duration: float = 1.0) -> List[Dict]:
        """Merge subtitles that are too short"""
        if not entries:
            return []
        
        merged_entries = []
        current_entry = entries[0].copy()
        
        for next_entry in entries[1:]:
            if current_entry.get('duration', 0) < min_duration:
                # Merge with next entry
                current_entry['text'] += ' ' + next_entry['text']
                current_entry['end_time'] = next_entry.get('end_time', current_entry.get('end_time', 0))
                current_entry['duration'] = current_entry['end_time'] - current_entry.get('start_time', 0)
            else:
                merged_entries.append(current_entry)
                current_entry = next_entry.copy()
        
        merged_entries.append(current_entry)
        return merged_entries