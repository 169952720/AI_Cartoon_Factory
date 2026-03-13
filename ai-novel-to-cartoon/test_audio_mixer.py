#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试音频混合器
"""

import os
import sys
import tempfile
from src.audio_generator.audio_mixer import AudioMixer, AudioTrack
from config import config

# 确保临时目录存在
os.makedirs(config.TEMP_DIR, exist_ok=True)

def test_audio_mixer():
    """测试音频混合器"""
    print("=== 测试音频混合器 ===")
    
    # 创建音频混合器实例
    mixer = AudioMixer()
    
    print(f"FFmpeg可用: {mixer.ffmpeg_available}")
    print(f"SoX可用: {mixer.sox_available}")
    
    # 测试1: 创建静音音频
    print("\n测试1: 创建静音音频")
    silence_path = mixer.create_silence(2.0)  # 2秒静音
    if silence_path:
        print(f"静音音频创建成功: {silence_path}")
        
        # 测试2: 加载音频信息
        print("\n测试2: 加载音频信息")
        audio_info = mixer.get_audio_info(silence_path)
        if audio_info:
            print(f"音频信息: {audio_info}")
        else:
            print("加载音频信息失败")
        
        # 测试3: 应用音频效果
        print("\n测试3: 应用音频效果")
        try:
            audio = mixer.load_audio(silence_path)
            if audio:
                # 创建效果配置
                effects = [
                    {"type": "reverb", "room_size": 0.5, "damping": 0.5, "wet_level": 0.3, "dry_level": 0.7},
                    {"type": "echo", "delay": 300, "decay": 0.4, "count": 3},
                    {"type": "compression", "threshold": -20.0, "ratio": 2.0}
                ]
                
                # 应用效果
                processed_audio = mixer.apply_effects(audio, effects)
                print("音频效果应用成功")
            else:
                print("加载音频失败")
        except Exception as e:
            print(f"应用音频效果失败: {e}")
        
        # 清理临时文件
        if os.path.exists(silence_path):
            os.remove(silence_path)
    else:
        print("创建静音音频失败")
    
    # 测试4: 测试批量混合
    print("\n测试4: 测试批量混合")
    try:
        # 创建多个静音音频作为测试
        test_tracks = []
        for i in range(2):
            silence_path = mixer.create_silence(1.0)
            if silence_path:
                track = AudioTrack(
                    track_id=f"test_{i}",
                    audio_path=silence_path,
                    start_time=0.0,
                    duration=1.0,
                    volume=1.0,
                    pan=0.0 if i == 0 else 0.5
                )
                test_tracks.append(track)
        
        if test_tracks:
            # 批量混合
            results = mixer.batch_mix_audio([test_tracks])
            print(f"批量混合结果: {results}")
            
            # 清理临时文件
            for track in test_tracks:
                if os.path.exists(track.audio_path):
                    os.remove(track.audio_path)
            
            # 清理混合结果
            for result in results:
                if result and os.path.exists(result):
                    os.remove(result)
        else:
            print("创建测试轨道失败")
    except Exception as e:
        print(f"批量混合测试失败: {e}")
    
    print("\n=== 测试完成 ===")

if __name__ == "__main__":
    test_audio_mixer()
