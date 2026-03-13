import json
import os
import shutil
import sqlite3
from datetime import datetime
from dataclasses import dataclass, field
from enum import Enum
import zipfile


class BackupType(Enum):
    FULL = "full"
    INCREMENTAL = "incremental"
    SCHEMA_ONLY = "schema_only"


class CleanupRule(Enum):
    OLDER_THAN_DAYS = "older_than_days"
    KEEP_LATEST_N = "keep_latest_n"
    BY_SIZE = "by_size"


@dataclass
class BackupInfo:
    backup_id: str
    backup_type: BackupType
    created_at: str
    created_by: str = "system"
    file_path: str = ""
    file_size: int = 0
    description: str = ""
    items_count: int = 0


@dataclass
class CleanupConfig:
    rule: CleanupRule
    days_threshold: int = 30
    keep_count: int = 10
    max_size_mb: int = 100


@dataclass
class ImportResult:
    success: bool
    imported_count: int = 0
    failed_count: int = 0
    errors: list = field(default_factory=list)
    warnings: list = field(default_factory=list)


@dataclass
class DatabaseStats:
    total_items: int = 0
    total_size_bytes: int = 0
    last_updated: str = ""
    item_types: dict = field(default_factory=dict)
    tags_count: int = 0
    recent_activity: list = field(default_factory=list)


class DatabaseManager:
    def __init__(self, db_path: str = "data/character_db", backup_path: str = "data/backups"):
        self.db_path = db_path
        self.backup_path = backup_path
        self._ensure_paths()

    def _ensure_paths(self):
        for path in [self.db_path, self.backup_path]:
            if not os.path.exists(path):
                os.makedirs(path, exist_ok=True)

    def create_backup(self, backup_type: BackupType = BackupType.FULL,
                     description: str = "", created_by: str = "user") -> BackupInfo:
        backup_id = f"backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        timestamp = datetime.now().isoformat()
        
        backup_file = os.path.join(self.backup_path, f"{backup_id}.zip")
        
        try:
            items_count = 0
            with zipfile.ZipFile(backup_file, 'w', zipfile.ZIP_DEFLATED) as zipf:
                if os.path.exists(self.db_path):
                    for root, dirs, files in os.walk(self.db_path):
                        for file in files:
                            file_path = os.path.join(root, file)
                            arcname = os.path.relpath(file_path, self.db_path)
                            zipf.write(file_path, arcname)
                            items_count += 1
            
            file_size = os.path.getsize(backup_file)
            
            backup_info = BackupInfo(
                backup_id=backup_id,
                backup_type=backup_type,
                created_at=timestamp,
                created_by=created_by,
                file_path=backup_file,
                file_size=file_size,
                description=description,
                items_count=items_count
            )
            
            self._save_backup_metadata(backup_info)
            return backup_info
            
        except Exception as e:
            if os.path.exists(backup_file):
                os.remove(backup_file)
            raise Exception(f"备份失败: {str(e)}")

    def _save_backup_metadata(self, backup_info: BackupInfo):
        metadata_file = os.path.join(self.backup_path, "backups_metadata.json")
        backups = []
        
        if os.path.exists(metadata_file):
            try:
                with open(metadata_file, 'r', encoding='utf-8') as f:
                    backups = json.load(f)
            except:
                pass
        
        backups.append({
            "backup_id": backup_info.backup_id,
            "backup_type": backup_info.backup_type.value,
            "created_at": backup_info.created_at,
            "created_by": backup_info.created_by,
            "file_path": backup_info.file_path,
            "file_size": backup_info.file_size,
            "description": backup_info.description,
            "items_count": backup_info.items_count
        })
        
        with open(metadata_file, 'w', encoding='utf-8') as f:
            json.dump(backups, f, ensure_ascii=False, indent=2)

    def list_backups(self) -> list:
        metadata_file = os.path.join(self.backup_path, "backups_metadata.json")
        
        if not os.path.exists(metadata_file):
            return []
        
        try:
            with open(metadata_file, 'r', encoding='utf-8') as f:
                backups_data = json.load(f)
            
            backups = []
            for data in backups_data:
                backups.append(BackupInfo(
                    backup_id=data["backup_id"],
                    backup_type=BackupType(data["backup_type"]),
                    created_at=data["created_at"],
                    created_by=data.get("created_by", "system"),
                    file_path=data.get("file_path", ""),
                    file_size=data.get("file_size", 0),
                    description=data.get("description", ""),
                    items_count=data.get("items_count", 0)
                ))
            
            backups.sort(key=lambda x: x.created_at, reverse=True)
            return backups
            
        except Exception:
            return []

    def restore_backup(self, backup_id: str) -> bool:
        backups = self.list_backups()
        target_backup = next((b for b in backups if b.backup_id == backup_id), None)
        
        if not target_backup or not os.path.exists(target_backup.file_path):
            return False
        
        temp_path = f"{self.db_path}_temp"
        old_path = f"{self.db_path}_old"
        
        try:
            if os.path.exists(temp_path):
                shutil.rmtree(temp_path)
            
            os.makedirs(temp_path, exist_ok=True)
            
            with zipfile.ZipFile(target_backup.file_path, 'r') as zipf:
                zipf.extractall(temp_path)
            
            if os.path.exists(self.db_path):
                if os.path.exists(old_path):
                    shutil.rmtree(old_path)
                shutil.move(self.db_path, old_path)
            
            shutil.move(temp_path, self.db_path)
            
            if os.path.exists(old_path):
                shutil.rmtree(old_path)
            
            return True
            
        except Exception as e:
            if os.path.exists(temp_path):
                shutil.rmtree(temp_path)
            if os.path.exists(old_path) and os.path.exists(self.db_path):
                if os.path.exists(self.db_path):
                    shutil.rmtree(self.db_path)
                shutil.move(old_path, self.db_path)
            return False

    def delete_backup(self, backup_id: str) -> bool:
        backups = self.list_backups()
        target_backup = next((b for b in backups if b.backup_id == backup_id), None)
        
        if not target_backup:
            return False
        
        if os.path.exists(target_backup.file_path):
            os.remove(target_backup.file_path)
        
        metadata_file = os.path.join(self.backup_path, "backups_metadata.json")
        if os.path.exists(metadata_file):
            try:
                with open(metadata_file, 'r', encoding='utf-8') as f:
                    backups_data = json.load(f)
                
                backups_data = [b for b in backups_data if b["backup_id"] != backup_id]
                
                with open(metadata_file, 'w', encoding='utf-8') as f:
                    json.dump(backups_data, f, ensure_ascii=False, indent=2)
            except:
                pass
        
        return True

    def export_data(self, export_path: str, data: list, format: str = "json") -> bool:
        try:
            if format == "json":
                with open(export_path, 'w', encoding='utf-8') as f:
                    json.dump(data, f, ensure_ascii=False, indent=2)
            elif format == "csv":
                import csv
                if data:
                    keys = data[0].keys()
                    with open(export_path, 'w', encoding='utf-8', newline='') as f:
                        writer = csv.DictWriter(f, fieldnames=keys)
                        writer.writeheader()
                        writer.writerows(data)
            return True
        except Exception:
            return False

    def import_data(self, import_path: str, format: str = "json") -> ImportResult:
        result = ImportResult(success=False)
        
        try:
            if format == "json":
                with open(import_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                
                result.success = True
                result.imported_count = len(data)
                result.data = data
            
            elif format == "csv":
                import csv
                data = []
                with open(import_path, 'r', encoding='utf-8') as f:
                    reader = csv.DictReader(f)
                    for row in reader:
                        data.append(row)
                
                result.success = True
                result.imported_count = len(data)
                result.data = data
            
        except Exception as e:
            result.errors.append(str(e))
        
        return result

    def cleanup_backups(self, config: CleanupConfig) -> dict:
        backups = self.list_backups()
        deleted_count = 0
        freed_space = 0
        
        if config.rule == CleanupRule.OLDER_THAN_DAYS:
            cutoff = datetime.now().timestamp() - (config.days_threshold * 86400)
            for backup in backups:
                backup_time = datetime.fromisoformat(backup.created_at).timestamp()
                if backup_time < cutoff:
                    if self.delete_backup(backup.backup_id):
                        deleted_count += 1
                        freed_space += backup.file_size
        
        elif config.rule == CleanupRule.KEEP_LATEST_N:
            if len(backups) > config.keep_count:
                for backup in backups[config.keep_count:]:
                    if self.delete_backup(backup.backup_id):
                        deleted_count += 1
                        freed_space += backup.file_size
        
        elif config.rule == CleanupRule.BY_SIZE:
            max_size = config.max_size_mb * 1024 * 1024
            total_size = sum(b.file_size for b in backups)
            
            if total_size > max_size:
                for backup in reversed(backups):
                    if total_size <= max_size:
                        break
                    if self.delete_backup(backup.backup_id):
                        deleted_count += 1
                        freed_space += backup.file_size
                        total_size -= backup.file_size
        
        return {
            "deleted_count": deleted_count,
            "freed_space_bytes": freed_space,
            "freed_space_mb": freed_space / (1024 * 1024)
        }

    def get_database_stats(self, db_stats_source=None) -> DatabaseStats:
        stats = DatabaseStats()
        
        try:
            total_size = 0
            if os.path.exists(self.db_path):
                for root, dirs, files in os.walk(self.db_path):
                    for file in files:
                        file_path = os.path.join(root, file)
                        total_size += os.path.getsize(file_path)
            
            stats.total_size_bytes = total_size
            stats.last_updated = datetime.now().isoformat()
            
            if db_stats_source:
                stats.total_items = db_stats_source.get("total_items", 0)
                stats.item_types = db_stats_source.get("item_types", {})
                stats.tags_count = db_stats_source.get("tags_count", 0)
        
        except Exception:
            pass
        
        return stats

    def vacuum_database(self) -> bool:
        try:
            sqlite_path = os.path.join(self.db_path, "characters.db")
            if os.path.exists(sqlite_path):
                conn = sqlite3.connect(sqlite_path)
                conn.execute("VACUUM")
                conn.close()
            return True
        except Exception:
            return False

    def get_storage_info(self) -> dict:
        try:
            import psutil
            disk = psutil.disk_usage(self.db_path)
            return {
                "total_bytes": disk.total,
                "used_bytes": disk.used,
                "free_bytes": disk.free,
                "used_percent": disk.percent
            }
        except ImportError:
            return {"error": "psutil not available"}
        except Exception:
            return {"error": "Failed to get storage info"}
