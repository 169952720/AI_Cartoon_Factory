"""
video_fix_system.py

AI漫剧系统视频播放修复模块
解决MP4格式播放问题
"""

import os
import sys
import json
import time
import subprocess
import logging
from pathlib import Path
from typing import Dict, List, Optional, Tuple
import tempfile
import shutil

# 设置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class VideoFixSystem:
    """视频修复系统"""
    
    def __init__(self):
        self.supported_formats = ['.mp4', '.avi', '.mov', '.mkv', '.webm']
        self.ffmpeg_path = self.find_ffmpeg()
        self.temp_dir = Path("temp/videos")
        self.temp_dir.mkdir(parents=True, exist_ok=True)
        
    def find_ffmpeg(self) -> Optional[str]:
        """查找ffmpeg路径"""
        # 检查常见路径
        possible_paths = [
            'ffmpeg',
            'ffmpeg.exe',
            '/usr/bin/ffmpeg',
            '/usr/local/bin/ffmpeg',
            'C:\\ffmpeg\\bin\\ffmpeg.exe',
            'C:\\Program Files\\ffmpeg\\bin\\ffmpeg.exe'
        ]
        
        for path in possible_paths:
            try:
                result = subprocess.run([path, '-version'], 
                                      capture_output=True, 
                                      text=True)
                if result.returncode == 0:
                    logger.info(f"找到ffmpeg: {path}")
                    return path
            except:
                continue
        
        logger.warning("未找到ffmpeg，将尝试安装")
        return None
    
    def install_ffmpeg(self) -> bool:
        """安装ffmpeg"""
        try:
            import platform
            system = platform.system()
            
            if system == "Windows":
                # Windows安装
                import requests
                import zipfile
                
                # 下载ffmpeg
                url = "https://github.com/BtbN/FFmpeg-Builds/releases/download/latest/ffmpeg-master-latest-win64-gpl.zip"
                response = requests.get(url, stream=True)
                
                with open("ffmpeg.zip", "wb") as f:
                    for chunk in response.iter_content(chunk_size=8192):
                        f.write(chunk)
                
                # 解压
                with zipfile.ZipFile("ffmpeg.zip", 'r') as zip_ref:
                    zip_ref.extractall("ffmpeg")
                
                # 添加到环境变量
                ffmpeg_path = Path("ffmpeg/ffmpeg-master-latest-win64-gpl/bin/ffmpeg.exe")
                if ffmpeg_path.exists():
                    self.ffmpeg_path = str(ffmpeg_path)
                    return True
            
            elif system == "Linux":
                # Linux安装
                subprocess.run(['sudo', 'apt-get', 'update'], check=True)
                subprocess.run(['sudo', 'apt-get', 'install', '-y', 'ffmpeg'], check=True)
                self.ffmpeg_path = 'ffmpeg'
                return True
            
            elif system == "Darwin":  # macOS
                subprocess.run(['brew', 'install', 'ffmpeg'], check=True)
                self.ffmpeg_path = 'ffmpeg'
                return True
                
        except Exception as e:
            logger.error(f"安装ffmpeg失败: {e}")
            return False
        
        return False
    
    def check_video_file(self, video_path: str) -> Dict:
        """检查视频文件完整性"""
        result = {
            'exists': False,
            'size': 0,
            'format': 'unknown',
            'duration': 0,
            'resolution': 'unknown',
            'codec': 'unknown',
            'bitrate': 0,
            'valid': False,
            'errors': []
        }
        
        try:
            path = Path(video_path)
            
            # 检查文件是否存在
            if not path.exists():
                result['errors'].append("文件不存在")
                return result
            
            result['exists'] = True
            result['size'] = path.stat().st_size
            
            # 检查文件大小
            if result['size'] < 1024:  # 小于1KB
                result['errors'].append("文件大小异常，可能已损坏")
            
            # 检查文件扩展名
            suffix = path.suffix.lower()
            result['format'] = suffix
            
            if suffix not in self.supported_formats:
                result['errors'].append(f"不支持的格式: {suffix}")
            
            # 尝试读取文件头
            try:
                with open(path, 'rb') as f:
                    header = f.read(100)
                    # 检查MP4文件头
                    if b'ftyp' in header:
                        result['format'] = '.mp4'
                        result['valid'] = True
            except:
                result['errors'].append("无法读取文件头")
            
            # 使用ffprobe获取视频信息
            if self.ffmpeg_path:
                try:
                    cmd = [
                        self.ffmpeg_path.replace('ffmpeg', 'ffprobe'),
                        '-v', 'error',
                        '-select_streams', 'v:0',
                        '-show_entries', 'stream=codec_name,width,height,duration,bit_rate',
                        '-of', 'json',
                        str(path)
                    ]
                    
                    output = subprocess.run(cmd, capture_output=True, text=True)
                    
                    if output.returncode == 0:
                        info = json.loads(output.stdout)
                        if 'streams' in info and len(info['streams']) > 0:
                            stream = info['streams'][0]
                            result['codec'] = stream.get('codec_name', 'unknown')
                            result['resolution'] = f"{stream.get('width', 0)}x{stream.get('height', 0)}"
                            result['duration'] = float(stream.get('duration', 0))
                            result['bitrate'] = int(stream.get('bit_rate', 0))
                            result['valid'] = True
                    else:
                        result['errors'].append("无法解析视频信息")
                        
                except Exception as e:
                    result['errors'].append(f"ffprobe错误: {str(e)}")
        
        except Exception as e:
            result['errors'].append(f"检查过程出错: {str(e)}")
        
        return result
    
    def repair_video(self, input_path: str, output_path: Optional[str] = None) -> Tuple[bool, str]:
        """修复视频文件"""
        if not self.ffmpeg_path:
            if not self.install_ffmpeg():
                return False, "无法安装ffmpeg"
        
        try:
            input_path_obj = Path(input_path)
            if not input_path_obj.exists():
                return False, "输入文件不存在"
            
            if output_path is None:
                output_path = str(self.temp_dir / f"repaired_{input_path_obj.name}")
            
            # 使用ffmpeg修复视频
            cmd = [
                self.ffmpeg_path,
                '-i', str(input_path_obj),
                '-c:v', 'libx264',  # 使用H.264编码
                '-preset', 'medium',
                '-crf', '23',  # 质量参数，23是默认值
                '-c:a', 'aac',  # 使用AAC音频
                '-b:a', '128k',  # 音频比特率
                '-movflags', '+faststart',  # 优化网络播放
                '-y',  # 覆盖输出文件
                str(output_path)
            ]
            
            logger.info(f"执行命令: {' '.join(cmd)}")
            
            # 运行修复命令
            process = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=300  # 5分钟超时
            )
            
            if process.returncode == 0:
                # 检查修复后的文件
                check_result = self.check_video_file(output_path)
                if check_result['valid']:
                    return True, output_path
                else:
                    return False, f"修复后文件无效: {check_result['errors']}"
            else:
                error_msg = process.stderr
                logger.error(f"修复失败: {error_msg}")
                return False, f"修复失败: {error_msg}"
                
        except subprocess.TimeoutExpired:
            return False, "修复超时"
        except Exception as e:
            return False, f"修复过程出错: {str(e)}"
    
    def fix_video(self, video_path: str, output_path: str = None) -> Tuple[bool, str]:
        """修复视频文件（兼容旧版本）"""
        return self.repair_video(video_path, output_path)
    
    def batch_fix_videos(self, video_paths: List[str]) -> List[Dict]:
        """批量修复视频文件"""
        results = []
        
        for video_path in video_paths:
            success, message = self.repair_video(video_path)
            results.append({
                'input': video_path,
                'success': success,
                'message': message
            })
        
        return results
    
    def convert_to_mp4(self, input_path: str, output_path: Optional[str] = None) -> Tuple[bool, str]:
        """转换为标准MP4格式"""
        if not self.ffmpeg_path:
            if not self.install_ffmpeg():
                return False, "无法安装ffmpeg"
        
        try:
            input_path_obj = Path(input_path)
            if not input_path_obj.exists():
                return False, "输入文件不存在"
            
            if output_path is None:
                output_path = str(self.temp_dir / f"converted_{input_path_obj.stem}.mp4")
            
            # 转换为标准MP4格式
            cmd = [
                self.ffmpeg_path,
                '-i', str(input_path_obj),
                '-c:v', 'libx264',  # 视频编码
                '-profile:v', 'high',  # 编码配置
                '-level', '4.0',  # 编码级别
                '-pix_fmt', 'yuv420p',  # 像素格式（兼容性最好）
                '-preset', 'fast',
                '-crf', '22',
                '-c:a', 'aac',
                '-b:a', '128k',
                '-movflags', '+faststart',
                '-f', 'mp4',
                '-y',
                str(output_path)
            ]
            
            logger.info(f"转换命令: {' '.join(cmd)}")
            
            process = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=300
            )
            
            if process.returncode == 0:
                # 验证转换结果
                check_result = self.check_video_file(output_path)
                if check_result['valid'] and check_result['format'] == '.mp4':
                    return True, output_path
                else:
                    return False, f"转换后文件无效: {check_result['errors']}"
            else:
                return False, f"转换失败: {process.stderr}"
                
        except Exception as e:
            return False, f"转换过程出错: {str(e)}"
    
    def optimize_for_web(self, input_path: str, resolution: str = "720p") -> Tuple[bool, str]:
        """为网页播放优化视频"""
        if not self.ffmpeg_path:
            if not self.install_ffmpeg():
                return False, "无法安装ffmpeg"
        
        try:
            input_path_obj = Path(input_path)
            if not input_path_obj.exists():
                return False, "输入文件不存在"
            
            # 分辨率映射
            resolution_map = {
                "480p": "854x480",
                "720p": "1280x720",
                "1080p": "1920x1080"
            }
            
            resolution_str = resolution_map.get(resolution, "1280x720")
            output_path = str(self.temp_dir / f"web_{resolution}_{input_path_obj.stem}.mp4")
            
            # 优化命令
            cmd = [
                self.ffmpeg_path,
                '-i', str(input_path_obj),
                '-vf', f'scale={resolution_str}:force_original_aspect_ratio=decrease,pad={resolution_str}:(ow-iw)/2:(oh-ih)/2',
                '-c:v', 'libx264',
                '-profile:v', 'main',
                '-level', '3.1',
                '-pix_fmt', 'yuv420p',
                '-preset', 'fast',
                '-crf', '23',
                '-c:a', 'aac',
                '-b:a', '96k',
                '-movflags', '+faststart',
                '-f', 'mp4',
                '-y',
                str(output_path)
            ]
            
            logger.info(f"优化命令: {' '.join(cmd)}")
            
            process = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=300
            )
            
            if process.returncode == 0:
                return True, output_path
            else:
                return False, f"优化失败: {process.stderr}"
                
        except Exception as e:
            return False, f"优化过程出错: {str(e)}"
    
    def create_sample_video(self, duration: int = 10) -> Tuple[bool, str]:
        """创建测试视频（用于诊断）"""
        if not self.ffmpeg_path:
            if not self.install_ffmpeg():
                return False, "无法安装ffmpeg"
        
        try:
            output_path = str(self.temp_dir / f"sample_{int(time.time())}.mp4")
            
            # 使用ffmpeg创建测试视频
            cmd = [
                self.ffmpeg_path,
                '-f', 'lavfi',
                '-i', f'color=c=blue:s=1280x720:d={duration}',
                '-vf', 'drawtext=text="测试视频":fontcolor=white:fontsize=60:x=(w-text_w)/2:y=(h-text_h)/2',
                '-c:v', 'libx264',
                '-pix_fmt', 'yuv420p',
                '-t', str(duration),
                '-y',
                str(output_path)
            ]
            
            process = subprocess.run(cmd, capture_output=True, text=True)
            
            if process.returncode == 0:
                return True, output_path
            else:
                return False, f"创建测试视频失败: {process.stderr}"
                
        except Exception as e:
            return False, f"创建测试视频出错: {str(e)}"
    
    def get_video_info_html(self, video_path: str) -> str:
        """获取视频信息的HTML显示"""
        info = self.check_video_file(video_path)
        
        html = f"""
        <div class="video-info-card">
            <h3>📊 视频信息分析</h3>
            <table class="data-table">
                <tr>
                    <td><strong>文件路径</strong></td>
                    <td>{video_path}</td>
                </tr>
                <tr>
                    <td><strong>文件存在</strong></td>
                    <td>{'✅ 是' if info['exists'] else '❌ 否'}</td>
                </tr>
                <tr>
                    <td><strong>文件大小</strong></td>
                    <td>{info['size'] / 1024 / 1024:.2f} MB</td>
                </tr>
                <tr>
                    <td><strong>视频格式</strong></td>
                    <td>{info['format']}</td>
                </tr>
                <tr>
                    <td><strong>视频编码</strong></td>
                    <td>{info['codec']}</td>
                </tr>
                <tr>
                    <td><strong>分辨率</strong></td>
                    <td>{info['resolution']}</td>
                </tr>
                <tr>
                    <td><strong>时长</strong></td>
                    <td>{info['duration']:.2f} 秒</td>
                </tr>
                <tr>
                    <td><strong>比特率</strong></td>
                    <td>{info['bitrate'] / 1000:.0f} kbps</td>
                </tr>
                <tr>
                    <td><strong>文件状态</strong></td>
                    <td>{'✅ 有效' if info['valid'] else '❌ 无效'}</td>
                </tr>
            </table>
        """
        
        if info['errors']:
            html += """
            <div class="message message-error">
                <h4>❌ 发现错误：</h4>
                <ul>
            """
            for error in info['errors']:
                html += f"<li>{error}</li>"
            html += """
                </ul>
            </div>
            """
        
        html += "</div>"
        return html
    
    def clean_temp_files(self):
        """清理临时文件"""
        try:
            if self.temp_dir.exists():
                shutil.rmtree(self.temp_dir)
                self.temp_dir.mkdir(parents=True, exist_ok=True)
                logger.info("临时文件已清理")
        except Exception as e:
            logger.error(f"清理临时文件失败: {e}")

# 集成到Streamlit应用
def create_video_fix_ui():
    """创建视频修复UI"""
    import streamlit as st
    
    st.markdown("""
    <style>
    .video-fix-container {
        background: white;
        border-radius: 10px;
        padding: 20px;
        margin: 20px 0;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    }
    
    .video-player-container {
        background: #f8f9fa;
        border-radius: 10px;
        padding: 20px;
        margin: 20px 0;
        text-align: center;
    }
    
    .action-buttons {
        display: flex;
        gap: 10px;
        margin: 20px 0;
        flex-wrap: wrap;
    }
    
    .status-indicator {
        padding: 10px;
        border-radius: 5px;
        margin: 10px 0;
        font-weight: bold;
    }
    
    .status-success {
        background: #d4edda;
        color: #155724;
        border: 1px solid #c3e6cb;
    }
    
    .status-error {
        background: #f8d7da;
        color: #721c24;
        border: 1px solid #f5c6cb;
    }
    
    .status-warning {
        background: #fff3cd;
        color: #856404;
        border: 1px solid #ffeaa7;
    }
    </style>
    """, unsafe_allow_html=True)
    
    st.title("🎬 视频播放修复中心")
    
    # 初始化修复系统
    if 'video_fixer' not in st.session_state:
        st.session_state.video_fixer = VideoFixSystem()
    
    fixer = st.session_state.video_fixer
    
    # 检查ffmpeg状态
    st.subheader("🔧 系统状态")
    if fixer.ffmpeg_path:
        st.success(f"✅ ffmpeg 已就绪: {fixer.ffmpeg_path}")
    else:
        st.warning("⚠️ ffmpeg 未找到，正在尝试安装...")
        if fixer.install_ffmpeg():
            st.success("✅ ffmpeg 安装成功")
        else:
            st.error("❌ ffmpeg 安装失败，请手动安装")
    
    # 选项卡
    tab1, tab2, tab3, tab4 = st.tabs([
        "🔍 视频诊断",
        "🛠️ 视频修复",
        "🔄 格式转换",
        "⚡ 快速测试"
    ])
    
    video_path = None
    
    with tab1:
        st.header("视频文件诊断")
        
        # 视频文件上传或选择
        video_source = st.radio("选择视频来源", ["上传文件", "选择现有文件"])
        
        if video_source == "上传文件":
            uploaded_file = st.file_uploader(
                "上传视频文件",
                type=['mp4', 'avi', 'mov', 'mkv', 'webm']
            )
            
            if uploaded_file:
                # 保存上传的文件
                temp_path = fixer.temp_dir / uploaded_file.name
                with open(temp_path, "wb") as f:
                    f.write(uploaded_file.getbuffer())
                video_path = str(temp_path)
        
        else:
            # 列出现有视频文件
            video_dir = Path("data/videos")
            if video_dir.exists():
                video_files = list(video_dir.glob("*.mp4"))
                if video_files:
                    selected_file = st.selectbox(
                        "选择视频文件",
                        [str(f) for f in video_files]
                    )
                    video_path = selected_file
                else:
                    st.warning("未找到视频文件")
        
        if video_path:
            # 显示视频信息
            st.markdown(f"### 分析文件: `{Path(video_path).name}`")
            
            # 检查视频
            with st.spinner("正在分析视频文件..."):
                video_info = fixer.check_video_file(video_path)
            
            # 显示信息
            st.markdown(fixer.get_video_info_html(video_path), unsafe_allow_html=True)
            
            # 显示视频预览
            if video_info['valid']:
                st.markdown("### 视频预览")
                st.video(video_path)
            else:
                st.error("视频文件无效，无法预览")
    
    with tab2:
        st.header("视频修复工具")
        
        if video_path:
            st.markdown(f"### 修复文件: `{Path(video_path).name}`")
            
            col1, col2 = st.columns(2)
            
            with col1:
                if st.button("🔧 修复视频文件", use_container_width=True):
                    with st.spinner("正在修复视频..."):
                        success, result = fixer.repair_video(video_path)
                    
                    if success:
                        st.success(f"✅ 修复成功！文件已保存到: {result}")
                        st.video(result)
                    else:
                        st.error(f"❌ 修复失败: {result}")
            
            with col2:
                resolution = st.selectbox("选择分辨率", ["480p", "720p", "1080p"])
                if st.button("� 优化网页播放", use_container_width=True):
                    with st.spinner("正在优化视频..."):
                        success, result = fixer.optimize_for_web(video_path, resolution)
                    
                    if success:
                        st.success(f"✅ 优化成功！文件已保存到: {result}")
                        st.video(result)
                    else:
                        st.error(f"❌ 优化失败: {result}")
        else:
            st.info("请先在'视频诊断'选项卡中选择或上传视频文件")
    
    with tab3:
        st.header("格式转换工具")
        
        st.markdown("""
        ### 支持的转换格式
        - **输入格式**: MP4, AVI, MOV, MKV, WEBM
        - **输出格式**: MP4 (H.264/AAC)
        """)
        
        if video_path:
            st.markdown(f"### 转换文件: `{Path(video_path).name}`")
            
            if st.button("🔄 转换为标准MP4", use_container_width=True):
                with st.spinner("正在转换格式..."):
                    success, result = fixer.convert_to_mp4(video_path)
                
                if success:
                    st.success(f"✅ 转换成功！文件已保存到: {result}")
                    
                    # 显示转换前后对比
                    col1, col2 = st.columns(2)
                    with col1:
                        st.markdown("**原文件**")
                        st.caption(f"格式: {Path(video_path).suffix}")
                    with col2:
                        st.markdown("**转换后**")
                        st.caption("格式: .mp4")
                    
                    st.video(result)
                else:
                    st.error(f"❌ 转换失败: {result}")
        else:
            st.info("请先在'视频诊断'选项卡中选择或上传视频文件")
    
    with tab4:
        st.header("快速测试")
        
        st.markdown("""
        ### 测试步骤
        1. 创建测试视频
        2. 验证播放功能
        3. 检查系统兼容性
        """)
        
        duration = st.slider("视频时长（秒）", 5, 30, 10)
        
        if st.button("� 创建测试视频", use_container_width=True):
            with st.spinner("正在创建测试视频..."):
                success, result = fixer.create_sample_video(duration)
            
            if success:
                st.success(f"✅ 测试视频创建成功！")
                st.video(result)
                
                # 显示视频信息
                video_info = fixer.check_video_file(result)
                st.json(video_info)
            else:
                st.error(f"❌ 创建失败: {result}")
    
    # 清理临时文件
    if st.button("🧹 清理临时文件"):
        fixer.clean_temp_files()
        st.success("✅ 临时文件已清理")

if __name__ == "__main__":
    # 测试视频修复系统
    video_system = VideoFixSystem()
    
    # 检查ffmpeg
    if video_system.ffmpeg_path:
        print(f"✓ ffmpeg 已找到: {video_system.ffmpeg_path}")
    else:
        print("⚠️ ffmpeg 未找到，尝试安装...")
        if video_system.install_ffmpeg():
            print("✓ ffmpeg 安装成功")
        else:
            print("✗ ffmpeg 安装失败")
    
    # 测试视频检查
    test_video = "test_video.mp4"
    if Path(test_video).exists():
        print(f"\n检查视频: {test_video}")
        result = video_system.check_video_file(test_video)
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        print(f"\n测试视频 {test_video} 不存在")
    
    print("\n视频修复系统初始化完成!")
    
    # 如果直接运行，启动Streamlit UI
    try:
        import streamlit
        create_video_fix_ui()
    except ImportError:
        print("Streamlit 未安装，跳过UI启动")