import os
import subprocess
import requests
import zipfile
from pathlib import Path


class VideoFixer:
    """视频修复工具类"""
    
    def __init__(self):
        self.ffmpeg_path = self._find_ffmpeg()
    
    def _find_ffmpeg(self):
        """查找FFmpeg"""
        try:
            # 尝试执行ffmpeg命令
            result = subprocess.run(['ffmpeg', '-version'], capture_output=True, text=True)
            if result.returncode == 0:
                return 'ffmpeg'
        except:
            pass
        return None
    
    def install_ffmpeg(self):
        """安装FFmpeg"""
        try:
            
            # 根据系统下载FFmpeg
            if os.name == 'nt':  # Windows
                # 下载Windows版本的FFmpeg
                url = "https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-essentials.zip"
                temp_zip = Path("temp") / "ffmpeg.zip"
                
                # 创建temp目录
                Path("temp").mkdir(exist_ok=True)
                
                # 下载文件
                response = requests.get(url, stream=True)
                total_size = int(response.headers.get('content-length', 0))
                downloaded_size = 0
                
                with open(temp_zip, 'wb') as f:
                    for chunk in response.iter_content(chunk_size=8192):
                        if chunk:
                            f.write(chunk)
                            downloaded_size += len(chunk)
                
                # 解压文件
                with zipfile.ZipFile(temp_zip, 'r') as zip_ref:
                    # 找到bin目录
                    for name in zip_ref.namelist():
                        if name.endswith('bin/ffmpeg.exe'):
                            # 提取到temp目录
                            zip_ref.extract(name, Path("temp"))
                            # 获取ffmpeg.exe的路径
                            ffmpeg_path = Path("temp") / name
                            return str(ffmpeg_path)
            else:
                # Linux/Mac系统
                return None
        except Exception as e:
            return None
    
    def check_video_file(self, video_path):
        """检查视频文件"""
        try:
            if not self.ffmpeg_path:
                return {'valid': False, 'error': 'FFmpeg not found'}
            
            result = subprocess.run(
                [self.ffmpeg_path, '-i', video_path],
                capture_output=True,
                text=True
            )
            
            return {
                'valid': result.returncode == 0,
                'error': result.stderr if result.returncode != 0 else None
            }
        except Exception as e:
            return {'valid': False, 'error': str(e)}
    
    def repair_video(self, input_path, output_path=None):
        """修复视频文件"""
        try:
            if not self.ffmpeg_path:
                return False, 'FFmpeg not found'
            
            if not output_path:
                output_path = str(Path(input_path).parent / f"fixed_{Path(input_path).name}")
            
            # 使用FFmpeg修复视频
            result = subprocess.run(
                [self.ffmpeg_path, '-i', input_path, '-c', 'copy', output_path],
                capture_output=True,
                text=True
            )
            
            if result.returncode == 0:
                return True, output_path
            else:
                return False, result.stderr
        except Exception as e:
            return False, str(e)
    
    def convert_to_mp4(self, input_path, output_path=None):
        """转换为标准MP4格式"""
        try:
            if not self.ffmpeg_path:
                return False, 'FFmpeg not found'
            
            if not output_path:
                output_path = str(Path(input_path).parent / f"converted_{Path(input_path).stem}.mp4")
            
            # 使用FFmpeg转换格式
            result = subprocess.run(
                [self.ffmpeg_path, '-i', input_path, '-c:v', 'libx264', '-c:a', 'aac', '-b:v', '2M', '-b:a', '128k', output_path],
                capture_output=True,
                text=True
            )
            
            if result.returncode == 0:
                return True, output_path
            else:
                return False, result.stderr
        except Exception as e:
            return False, str(e)
    
    def optimize_for_web(self, input_path, resolution="720p"):
        """为网页播放优化视频"""
        try:
            if not self.ffmpeg_path:
                return False, 'FFmpeg not found'
            
            output_path = str(Path(input_path).parent / f"web_{resolution}_{Path(input_path).stem}.mp4")
            
            # 根据分辨率设置参数
            resolution_map = {
                "480p": "854x480",
                "720p": "1280x720",
                "1080p": "1920x1080"
            }
            
            width, height = resolution_map.get(resolution, "1280x720").split('x')
            
            # 使用FFmpeg优化
            result = subprocess.run(
                [self.ffmpeg_path, '-i', input_path, '-vf', f"scale={width}:{height}", '-c:v', 'libx264', '-c:a', 'aac', '-b:v', '1.5M', '-b:a', '128k', '-preset', 'medium', output_path],
                capture_output=True,
                text=True
            )
            
            if result.returncode == 0:
                return True, output_path
            else:
                return False, result.stderr
        except Exception as e:
            return False, str(e)
    
    def create_sample_video(self, duration=10):
        """创建测试视频"""
        try:
            if not self.ffmpeg_path:
                return False, 'FFmpeg not found'
            
            output_path = str(Path("temp") / f"test_video_{int(os.time())}.mp4")
            
            # 创建测试视频
            result = subprocess.run(
                [self.ffmpeg_path, '-f', 'lavfi', '-i', f"color=c=blue:s=1280x720:r=30", '-t', str(duration), '-c:v', 'libx264', output_path],
                capture_output=True,
                text=True
            )
            
            if result.returncode == 0:
                return True, output_path
            else:
                return False, result.stderr
        except Exception as e:
            return False, str(e)
    
    def get_video_info_html(self, video_path):
        """获取视频信息HTML"""
        try:
            if not self.ffmpeg_path:
                return "<div style='color: red;'>FFmpeg not found</div>"
            
            result = subprocess.run(
                [self.ffmpeg_path, '-i', video_path],
                capture_output=True,
                text=True
            )
            
            if result.returncode != 0:
                return f"<div style='color: red;'>Error: {result.stderr[:500]}</div>"
            
            info = result.stderr
            html = f"""
            <div style='background: #f8f9fa; padding: 15px; border-radius: 8px;'>
                <h4 style='color: #4B8BBE;'>视频信息</h4>
                <pre style='font-family: monospace; font-size: 12px; white-space: pre-wrap;'>{info}</pre>
            </div>
            """
            return html
        except Exception as e:
            return f"<div style='color: red;'>Error: {str(e)}</div>"
