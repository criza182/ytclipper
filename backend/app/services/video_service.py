"""
Service untuk pemrosesan video dengan ffmpeg
"""
import os
import ffmpeg
from pathlib import Path
from typing import Tuple


class VideoService:
    """Service untuk memotong dan memproses video"""
    
    def cut_video(
        self, 
        input_path: str, 
        output_path: str, 
        start_time: float, 
        end_time: float
    ) -> str:
        """
        Potong video dari start_time ke end_time
        Returns: path ke output file
        """
        try:
            print(f"✂️ Memotong video dari {start_time:.1f}s hingga {end_time:.1f}s...")
            
            duration = end_time - start_time
            
            # Metode 1: Copy codec (cepat, tapi mungkin tidak frame-accurate)
            try:
                (
                    ffmpeg
                    .input(input_path, ss=start_time)
                    .output(
                        output_path,
                        t=duration,
                        c='copy',  # copy codec tanpa re-encode
                        avoid_negative_ts=1
                    )
                    .overwrite_output()
                    .run(capture_stdout=True, capture_stderr=True, quiet=True)
                )
                
                # Verifikasi file output
                if os.path.exists(output_path) and os.path.getsize(output_path) > 0:
                    print(f"✅ Video berhasil dipotong (fast copy): {output_path}")
                    return output_path
                else:
                    raise Exception("Output file kosong atau tidak ada")
                    
            except Exception as e:
                print(f"⚠️ Fast copy gagal, mencoba re-encode: {str(e)}")
                
                # Metode 2: Re-encode (lebih lambat tapi lebih akurat)
                (
                    ffmpeg
                    .input(input_path)
                    .output(
                        output_path,
                        ss=start_time,
                        t=duration,
                        vcodec='libx264',
                        acodec='aac',
                        crf=23,  # Kualitas encoding (18-28, lower = better)
                        preset='fast',  # Preset encoding speed
                        **{'b:a': '128k'}  # Audio bitrate
                    )
                    .overwrite_output()
                    .run(capture_stdout=True, capture_stderr=True, quiet=True)
                )
                
                print(f"✅ Video berhasil dipotong (re-encode): {output_path}")
                return output_path
                
        except ffmpeg.Error as e:
            error_msg = e.stderr.decode() if e.stderr else str(e)
            raise Exception(f"Gagal memotong video: {error_msg}")
    
    def add_metadata(self, video_path: str, title: str, description: str = "") -> None:
        """
        Tambahkan metadata ke video
        """
        try:
            # Buat temp file
            temp_path = str(Path(video_path).with_suffix('.temp.mp4'))
            
            (
                ffmpeg
                .input(video_path)
                .output(
                    temp_path,
                    c='copy',
                    metadata=f'title={title}',
                    metadata_description=description
                )
                .overwrite_output()
                .run(capture_stdout=True, capture_stderr=True, quiet=True)
            )
            
            # Replace original dengan temp
            os.replace(temp_path, video_path)
            print(f"✅ Metadata ditambahkan ke video")
            
        except Exception as e:
            print(f"⚠️ Gagal menambahkan metadata: {str(e)}")
            # Non-critical error, tidak throw exception
    
    def get_video_info(self, video_path: str) -> dict:
        """
        Dapatkan informasi video (durasi, resolusi, dll)
        """
        try:
            probe = ffmpeg.probe(video_path)
            video_info = next(s for s in probe['streams'] if s['codec_type'] == 'video')
            
            duration = float(probe['format']['duration'])
            width = int(video_info['width'])
            height = int(video_info['height'])
            
            return {
                'duration': duration,
                'width': width,
                'height': height,
                'fps': eval(video_info.get('r_frame_rate', '30/1'))
            }
        except Exception as e:
            raise Exception(f"Gagal mendapatkan info video: {str(e)}")
    
    def convert_to_vertical(
        self,
        input_path: str,
        output_path: str,
        target_width: int = 1080,
        target_height: int = 1920,
        crop_position: str = "center"
    ) -> str:
        """
        Konversi video landscape ke format 9:16 vertical dengan smart cropping
        
        Args:
            input_path: Path ke video input
            output_path: Path untuk video output
            target_width: Lebar target (default 1080)
            target_height: Tinggi target (default 1920)
            crop_position: Posisi crop ("center", "top", "bottom")
        
        Returns:
            Path ke output file
        """
        try:
            print(f"📱 Mengkonversi ke format vertical 9:16...")
            
            # Dapatkan info video input
            video_info = self.get_video_info(input_path)
            input_width = video_info['width']
            input_height = video_info['height']
            
            print(f"   Input: {input_width}x{input_height}")
            print(f"   Target: {target_width}x{target_height}")
            
            # Hitung aspect ratio
            input_aspect = input_width / input_height
            target_aspect = target_width / target_height  # 9:16 = 0.5625
            
            # Jika video sudah vertical atau square, langsung scale
            if input_aspect <= 1.0:
                print(f"   Video sudah vertical/square, langsung scale...")
                (
                    ffmpeg
                    .input(input_path)
                    .output(
                        output_path,
                        vf=f'scale={target_width}:{target_height}:force_original_aspect_ratio=decrease,pad={target_width}:{target_height}:(ow-iw)/2:(oh-ih)/2',
                        vcodec='libx264',
                        acodec='aac',
                        crf=23,
                        preset='fast',
                        **{'b:a': '128k'}
                    )
                    .overwrite_output()
                    .run(capture_stdout=True, capture_stderr=True, quiet=True)
                )
            else:
                # Video landscape, perlu crop
                # Hitung crop size untuk mendapatkan 9:16 aspect ratio
                crop_width = int(input_height * target_aspect)
                crop_height = input_height
                
                # Pastikan crop width tidak melebihi input width
                if crop_width > input_width:
                    crop_width = input_width
                    crop_height = int(input_width / target_aspect)
                
                # Hitung posisi crop
                if crop_position == "center":
                    crop_x = (input_width - crop_width) // 2
                    crop_y = (input_height - crop_height) // 2
                elif crop_position == "top":
                    crop_x = (input_width - crop_width) // 2
                    crop_y = 0
                elif crop_position == "bottom":
                    crop_x = (input_width - crop_width) // 2
                    crop_y = input_height - crop_height
                else:
                    crop_x = (input_width - crop_width) // 2
                    crop_y = (input_height - crop_height) // 2
                
                print(f"   Crop: {crop_width}x{crop_height} at ({crop_x}, {crop_y})")
                
                # Apply crop dan scale
                (
                    ffmpeg
                    .input(input_path)
                    .output(
                        output_path,
                        vf=f'crop={crop_width}:{crop_height}:{crop_x}:{crop_y},scale={target_width}:{target_height}',
                        vcodec='libx264',
                        acodec='aac',
                        crf=23,
                        preset='fast',
                        **{'b:a': '128k'}
                    )
                    .overwrite_output()
                    .run(capture_stdout=True, capture_stderr=True, quiet=True)
                )
            
            print(f"✅ Video berhasil dikonversi ke 9:16: {output_path}")
            return output_path
            
        except ffmpeg.Error as e:
            error_msg = e.stderr.decode() if e.stderr else str(e)
            raise Exception(f"Gagal mengkonversi ke vertical: {error_msg}")
        except Exception as e:
            raise Exception(f"Gagal mengkonversi ke vertical: {str(e)}")
