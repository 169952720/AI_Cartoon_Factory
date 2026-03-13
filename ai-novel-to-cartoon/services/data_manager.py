import json
import shutil
from datetime import datetime
from pathlib import Path
import logging

logger = logging.getLogger(__name__)


class DataManager:
    """数据管理器 - 模拟数据库功能"""
    
    def __init__(self):
        self.data_dir = Path("data")
        self.backup_dir = self.data_dir / "backups"
        self.backup_dir.mkdir(parents=True, exist_ok=True)
        # 自动备份旧数据
        self.auto_backup()
        self.load_data()
    
    def auto_backup(self):
        """自动备份数据"""
        try:
            data_files = ["characters.json", "videos.json", "templates.json", "config.json", "users.json"]
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_subdir = self.backup_dir / timestamp
            backup_subdir.mkdir(exist_ok=True)
            
            for filename in data_files:
                source_path = self.data_dir / filename
                if source_path.exists():
                    backup_path = backup_subdir / filename
                    shutil.copy2(source_path, backup_path)
                    logger.info(f"备份数据文件: {filename} 到 {backup_subdir}")
        except Exception as e:
            logger.error(f"自动备份失败: {str(e)}")
    
    def load_data(self):
        """加载数据"""
        # 初始化数据文件
        data_files = {
            "characters.json": {"characters": [], "templates": []},
            "videos.json": {"videos": [], "history": []},
            "templates.json": {"templates": [], "categories": []},
            "config.json": {"settings": {}, "preferences": {}},
            "users.json": {"users": [], "sessions": []}
        }
        
        for filename, default_data in data_files.items():
            file_path = self.data_dir / filename
            if not file_path.exists():
                file_path.parent.mkdir(parents=True, exist_ok=True)
                with open(file_path, 'w', encoding='utf-8') as f:
                    json.dump(default_data, f, ensure_ascii=False, indent=2)
                logger.info(f"创建数据文件: {filename}")
    
    def save_character(self, character_data):
        """保存角色"""
        try:
            file_path = self.data_dir / "characters.json"
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # 添加ID和时间戳
            import uuid
            character_data['id'] = str(uuid.uuid4())
            character_data['created_at'] = datetime.now().isoformat()
            character_data['updated_at'] = datetime.now().isoformat()
            
            data['characters'].append(character_data)
            
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            
            return True, "角色保存成功"
        except Exception as e:
            return False, f"保存失败: {str(e)}"
    
    def get_characters(self, filters=None):
        """获取角色列表"""
        try:
            file_path = self.data_dir / "characters.json"
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            characters = data.get('characters', [])
            
            # 应用筛选
            if filters:
                for key, value in filters.items():
                    if value:
                        characters = [c for c in characters if str(c.get(key, '')).lower() == str(value).lower()]
            
            return True, characters
        except Exception as e:
            return False, []
    
    def save_video(self, video_data):
        """保存视频信息"""
        try:
            file_path = self.data_dir / "videos.json"
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # 添加ID和时间戳
            import uuid
            video_data['id'] = str(uuid.uuid4())
            video_data['created_at'] = datetime.now().isoformat()
            video_data['views'] = 0
            video_data['likes'] = 0
            
            data['videos'].append(video_data)
            
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            
            return True, "视频保存成功"
        except Exception as e:
            return False, f"保存失败: {str(e)}"
    
    def get_statistics(self):
        """获取统计数据"""
        try:
            # 读取角色数据
            char_file = self.data_dir / "characters.json"
            with open(char_file, 'r', encoding='utf-8') as f:
                char_data = json.load(f)
            
            # 读取视频数据
            video_file = self.data_dir / "videos.json"
            with open(video_file, 'r', encoding='utf-8') as f:
                video_data = json.load(f)
            
            stats = {
                'total_characters': len(char_data.get('characters', [])),
                'total_videos': len(video_data.get('videos', [])),
                'today_created': len([c for c in char_data.get('characters', []) 
                                    if c.get('created_at', '').startswith(datetime.now().strftime('%Y-%m-%d'))]),
                'total_views': sum(v.get('views', 0) for v in video_data.get('videos', [])),
                'total_likes': sum(v.get('likes', 0) for v in video_data.get('videos', []))
            }
            
            return True, stats
        except Exception as e:
            return False, {}
    
    def get_backups(self):
        """获取备份列表"""
        try:
            backups = []
            if self.backup_dir.exists():
                for backup_subdir in sorted(self.backup_dir.iterdir(), reverse=True):
                    if backup_subdir.is_dir():
                        backup_time = backup_subdir.name
                        backup_info = {
                            'time': backup_time,
                            'path': str(backup_subdir),
                            'files': [f.name for f in backup_subdir.iterdir() if f.is_file()]
                        }
                        backups.append(backup_info)
            return True, backups
        except Exception as e:
            return False, []
    
    def restore_from_backup(self, backup_time):
        """从备份恢复数据"""
        try:
            backup_subdir = self.backup_dir / backup_time
            if not backup_subdir.exists() or not backup_subdir.is_dir():
                return False, "备份不存在"
            
            data_files = ["characters.json", "videos.json", "templates.json", "config.json", "users.json"]
            for filename in data_files:
                backup_path = backup_subdir / filename
                if backup_path.exists():
                    target_path = self.data_dir / filename
                    shutil.copy2(backup_path, target_path)
                    logger.info(f"从备份恢复数据文件: {filename}")
            
            return True, "数据恢复成功"
        except Exception as e:
            return False, f"恢复失败: {str(e)}"
