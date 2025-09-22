import librosa
import numpy as np
import soundfile as sf
from pathlib import Path
from typing import Tuple, Optional
import logging

logger = logging.getLogger(__name__)

class AudioProcessor:
    def __init__(self):
        self.target_sr = 16000  # Target sample rate for Wav2Lip
        self.hop_length = 512
        self.n_mels = 80
    
    def load_audio(self, audio_path: str, sr: Optional[int] = None) -> Tuple[np.ndarray, int]:
        """
        Load audio file and resample if necessary
        Returns: (audio_data, sample_rate)
        """
        try:
            if sr is None:
                sr = self.target_sr
            
            audio, sample_rate = librosa.load(audio_path, sr=sr)
            logger.info(f"Loaded audio: {audio_path}, shape: {audio.shape}, sr: {sample_rate}")
            return audio, sample_rate
            
        except Exception as e:
            logger.error(f"Audio loading failed: {e}")
            return np.array([]), 0
    
    def save_audio(self, audio: np.ndarray, output_path: str, 
                  sample_rate: int = None) -> bool:
        """Save audio to file"""
        try:
            if sample_rate is None:
                sample_rate = self.target_sr
            
            sf.write(output_path, audio, sample_rate)
            logger.info(f"Audio saved: {output_path}")
            return True
            
        except Exception as e:
            logger.error(f"Audio saving failed: {e}")
            return False
    
    def resample_audio(self, audio: np.ndarray, orig_sr: int, 
                      target_sr: int) -> np.ndarray:
        """Resample audio to target sample rate"""
        try:
            if orig_sr == target_sr:
                return audio
            
            resampled = librosa.resample(audio, orig_sr=orig_sr, target_sr=target_sr)
            logger.info(f"Audio resampled: {orig_sr}Hz -> {target_sr}Hz")
            return resampled
            
        except Exception as e:
            logger.error(f"Audio resampling failed: {e}")
            return audio
    
    def normalize_audio(self, audio: np.ndarray) -> np.ndarray:
        """Normalize audio to [-1, 1] range"""
        try:
            if len(audio) == 0:
                return audio
            
            # Remove DC offset
            audio = audio - np.mean(audio)
            
            # Normalize to [-1, 1]
            max_val = np.max(np.abs(audio))
            if max_val > 0:
                audio = audio / max_val
            
            return audio
            
        except Exception as e:
            logger.error(f"Audio normalization failed: {e}")
            return audio
    
    def extract_mel_spectrogram(self, audio: np.ndarray, 
                               sample_rate: int) -> np.ndarray:
        """
        Extract mel spectrogram for lip sync
        Returns mel spectrogram with shape (n_mels, time_frames)
        """
        try:
            # Compute mel spectrogram
            mel_spec = librosa.feature.melspectrogram(
                y=audio,
                sr=sample_rate,
                n_mels=self.n_mels,
                hop_length=self.hop_length,
                fmax=8000
            )
            
            # Convert to log scale
            mel_spec_db = librosa.power_to_db(mel_spec, ref=np.max)
            
            logger.info(f"Mel spectrogram shape: {mel_spec_db.shape}")
            return mel_spec_db
            
        except Exception as e:
            logger.error(f"Mel spectrogram extraction failed: {e}")
            return np.array([])
    
    def get_audio_duration(self, audio_path: str) -> float:
        """Get audio duration in seconds"""
        try:
            audio, sr = librosa.load(audio_path, sr=None)
            duration = len(audio) / sr
            logger.info(f"Audio duration: {duration:.2f} seconds")
            return duration
            
        except Exception as e:
            logger.error(f"Duration calculation failed: {e}")
            return 0.0
    
    def trim_or_pad_audio(self, audio: np.ndarray, target_length: int) -> np.ndarray:
        """
        Trim or pad audio to target length
        """
        try:
            current_length = len(audio)
            
            if current_length > target_length:
                # Trim audio
                audio = audio[:target_length]
                logger.info(f"Audio trimmed: {current_length} -> {target_length}")
            elif current_length < target_length:
                # Pad audio with zeros
                padding = target_length - current_length
                audio = np.pad(audio, (0, padding), mode='constant')
                logger.info(f"Audio padded: {current_length} -> {target_length}")
            
            return audio
            
        except Exception as e:
            logger.error(f"Audio trim/pad failed: {e}")
            return audio
    
    def split_audio_by_segments(self, audio: np.ndarray, sample_rate: int, 
                              segment_length: float = 10.0) -> list:
        """
        Split audio into segments of specified length (in seconds)
        Returns list of audio segments
        """
        try:
            segment_samples = int(segment_length * sample_rate)
            segments = []
            
            for start in range(0, len(audio), segment_samples):
                end = min(start + segment_samples, len(audio))
                segment = audio[start:end]
                
                # Pad short segments
                if len(segment) < segment_samples:
                    padding = segment_samples - len(segment)
                    segment = np.pad(segment, (0, padding), mode='constant')
                
                segments.append(segment)
            
            logger.info(f"Audio split into {len(segments)} segments of {segment_length}s each")
            return segments
            
        except Exception as e:
            logger.error(f"Audio segmentation failed: {e}")
            return [audio]
    
    def apply_audio_effects(self, audio: np.ndarray, sample_rate: int,
                          remove_noise: bool = True, 
                          enhance_speech: bool = True) -> np.ndarray:
        """
        Apply basic audio enhancement effects
        """
        try:
            processed_audio = audio.copy()
            
            # Simple noise reduction using spectral subtraction
            if remove_noise:
                # Estimate noise from first 0.5 seconds
                noise_sample_length = min(int(0.5 * sample_rate), len(audio) // 4)
                noise_profile = np.mean(np.abs(audio[:noise_sample_length]))
                
                # Apply simple noise gate
                noise_threshold = noise_profile * 0.1
                processed_audio = np.where(
                    np.abs(processed_audio) < noise_threshold, 
                    processed_audio * 0.1, 
                    processed_audio
                )
                
                logger.info("Noise reduction applied")
            
            # Speech enhancement using spectral filtering
            if enhance_speech:
                # Apply high-pass filter to remove low-frequency noise
                from scipy import signal
                nyquist = sample_rate // 2
                low_cutoff = 80  # Hz
                high_cutoff = 8000  # Hz
                
                # Design bandpass filter
                low = low_cutoff / nyquist
                high = high_cutoff / nyquist
                b, a = signal.butter(5, [low, high], btype='band')
                
                processed_audio = signal.filtfilt(b, a, processed_audio)
                logger.info("Speech enhancement applied")
            
            return processed_audio
            
        except Exception as e:
            logger.error(f"Audio effects processing failed: {e}")
            return audio
    
    def get_audio_features(self, audio: np.ndarray, 
                          sample_rate: int) -> dict:
        """
        Extract various audio features for analysis
        """
        try:
            features = {}
            
            # Basic features
            features['duration'] = len(audio) / sample_rate
            features['rms_energy'] = np.sqrt(np.mean(audio**2))
            features['zero_crossing_rate'] = np.mean(librosa.feature.zero_crossing_rate(audio)[0])
            
            # Spectral features
            spectral_centroids = librosa.feature.spectral_centroid(y=audio, sr=sample_rate)[0]
            features['spectral_centroid_mean'] = np.mean(spectral_centroids)
            
            spectral_rolloff = librosa.feature.spectral_rolloff(y=audio, sr=sample_rate)[0]
            features['spectral_rolloff_mean'] = np.mean(spectral_rolloff)
            
            # MFCC features
            mfccs = librosa.feature.mfcc(y=audio, sr=sample_rate, n_mfcc=13)
            features['mfcc_mean'] = np.mean(mfccs, axis=1).tolist()
            
            logger.info("Audio features extracted successfully")
            return features
            
        except Exception as e:
            logger.error(f"Feature extraction failed: {e}")
            return {}