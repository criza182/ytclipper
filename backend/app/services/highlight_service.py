"""
Service untuk deteksi highlight menggunakan heuristik
"""
import re
from typing import List, Dict, Any, Optional
from app.models import Highlight


class HighlightService:
    """Service untuk menganalisis transkrip dan mendeteksi segment highlight terbaik"""
    
    # Kata kunci yang menandakan highlight (Indonesia dan Inggris)
    KEYWORDS_ID = [
        r'\bintinya\b',
        r'\bkesimpulannya\b',
        r'\byang penting\b',
        r'\btips\b',
        r'\bjadi\b',
        r'\bpokoknya\b',
        r'\bsingkatnya\b',
        r'\bcara\b',
        r'\bharus\b',
        r'\bperlu\b',
        r'\bingat\b',
        r'\bpenting\b',
        # Viral keywords
        r'\brahasia\b',
        r'\btrik\b',
        r'\bwajib\b',
        r'\bjangan sampai\b',
        r'\bhati-hati\b',
        r'\bternyata\b',
        r'\bjarang orang tahu\b',
        r'\bpertama kali\b',
    ]
    
    KEYWORDS_EN = [
        r'\bin summary\b',
        r'\bthe key point\b',
        r'\bimportant\b',
        r'\bremember\b',
        r'\btips?\b',
        r'\bthe main\b',
        r'\bin conclusion\b',
        r'\bto summarize\b',
        r'\bhow to\b',
        r'\byou should\b',
        r'\byou need\b',
        # Viral keywords
        r'\bsecret\b',
        r'\btrick\b',
        r'\bmust know\b',
        r'\bwatch out\b',
        r'\bdon\'t miss\b',
        r'\bamazing\b',
        r'\bfirst time\b',
        r'\bshocking\b',
    ]
    
    def __init__(self):
        # Compile regex patterns untuk performa
        self.keyword_patterns = [
            re.compile(pattern, re.IGNORECASE) 
            for pattern in (self.KEYWORDS_ID + self.KEYWORDS_EN)
        ]
    
    def score_segment(self, segment: Dict[str, Any]) -> float:
        """
        Hitung skor untuk satu segment transkrip
        Returns: skor 0-1
        """
        text = segment['text'].lower()
        duration = segment['end'] - segment['start']
        
        if duration == 0:
            return 0.0
        
        # 1. Keyword Score (0-0.4)
        keyword_score = 0.0
        keyword_matches = sum(1 for pattern in self.keyword_patterns if pattern.search(text))
        keyword_score = min(keyword_matches * 0.15, 0.4)
        
        # 2. Information Density Score (0-0.3)
        # Hitung tokens per second
        words = text.split()
        tokens_per_sec = len(words) / duration
        # Normalize: 2-4 words/sec dianggap optimal
        density_score = min(tokens_per_sec / 4.0, 1.0) * 0.3
        
        # 3. Length Score (0-0.2)
        # Preferensi segment yang tidak terlalu pendek atau panjang
        if 3 <= duration <= 10:
            length_score = 0.2
        elif 10 < duration <= 20:
            length_score = 0.15
        else:
            length_score = 0.1
        
        # 4. Question/Imperative Score (0-0.1)
        # Kalimat pertanyaan atau perintah sering penting
        question_score = 0.1 if ('?' in text or 'bagaimana' in text or 'how' in text) else 0.0
        
        total_score = keyword_score + density_score + length_score + question_score
        
        return min(total_score, 1.0)
    
    def find_best_window(
        self, 
        transcript: List[Dict[str, Any]], 
        min_duration: int = 30, 
        max_duration: int = 90
    ) -> Optional[Highlight]:
        """
        Temukan window terbaik dari transkrip
        Returns: Highlight object atau None
        """
        if not transcript:
            return None
        
        print(f"🔍 Menganalisis {len(transcript)} segmen transkrip...")
        
        # Score setiap segment
        for segment in transcript:
            segment['score'] = self.score_segment(segment)
        
        # Cari window dengan skor tertinggi
        best_window = None
        best_score = 0.0
        
        for i in range(len(transcript)):
            window_start = transcript[i]['start']
            
            # Coba berbagai ukuran window
            for j in range(i, len(transcript)):
                window_end = transcript[j]['end']
                window_duration = window_end - window_start
                
                # Hanya pertimbangkan window dalam range yang diinginkan
                if window_duration < min_duration:
                    continue
                elif window_duration > max_duration:
                    break
                
                # Hitung skor window (rata-rata skor segment dalam window)
                window_segments = transcript[i:j+1]
                window_score = sum(seg['score'] for seg in window_segments) / len(window_segments)
                
                # Bonus untuk window yang dekat dengan ukuran optimal
                optimal_duration = (min_duration + max_duration) / 2
                duration_diff = abs(window_duration - optimal_duration)
                duration_penalty = duration_diff / optimal_duration
                adjusted_score = window_score * (1 - duration_penalty * 0.2)
                
                if adjusted_score > best_score:
                    best_score = adjusted_score
                    best_window = {
                        'start': window_start,
                        'end': window_end,
                        'segments': window_segments,
                        'score': adjusted_score
                    }
        
        if best_window:
            # Gabungkan teks dari semua segment dalam window
            combined_text = ' '.join([seg['text'] for seg in best_window['segments']])
            
            print(f"✅ Highlight ditemukan:")
            print(f"   Waktu: {best_window['start']:.1f}s - {best_window['end']:.1f}s")
            print(f"   Durasi: {best_window['end'] - best_window['start']:.1f} detik")
            print(f"   Skor: {best_window['score']:.3f}")
            print(f"   Preview: {combined_text[:100]}...")
            
            return Highlight(
                start=best_window['start'],
                end=best_window['end'],
                score=best_window['score'],
                text=combined_text[:200]  # Preview 200 karakter pertama
            )
        
        # Fallback: ambil segment pertama jika tidak ada yang bagus
        print("⚠️ Tidak ada highlight optimal ditemukan, menggunakan fallback...")
        first_segments = transcript[:5]  # Ambil 5 segment pertama
        end_time = min(first_segments[-1]['end'], transcript[0]['start'] + max_duration)
        
        return Highlight(
            start=transcript[0]['start'],
            end=end_time,
            score=0.5,
            text=' '.join([seg['text'] for seg in first_segments])[:200]
        )
