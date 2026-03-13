import json
import os
from datetime import datetime
from dataclasses import dataclass, field
from enum import Enum
import hashlib


class VersionAction(Enum):
    CREATE = "create"
    UPDATE = "update"
    DELETE = "delete"
    MERGE = "merge"
    ROLLBACK = "rollback"


class BranchType(Enum):
    MAIN = "main"
    FEATURE = "feature"
    EXPERIMENT = "experiment"


@dataclass
class VersionDiff:
    field_name: str
    old_value: str = None
    new_value: str = None
    change_type: str = "modified"


@dataclass
class VersionCommit:
    commit_id: str
    parent_id: str = None
    version_number: int = 1
    action: VersionAction = VersionAction.UPDATE
    message: str = ""
    author: str = ""
    timestamp: str = ""
    diffs: list = field(default_factory=list)
    data_snapshot: dict = field(default_factory=dict)
    branch: str = "main"


@dataclass
class Branch:
    name: str
    branch_type: BranchType = BranchType.FEATURE
    created_at: str = ""
    created_by: str = ""
    description: str = ""
    parent_branch: str = "main"
    commits: list = field(default_factory=list)


class VersionControl:
    def __init__(self, storage_path: str = "data/version_control"):
        self.storage_path = storage_path
        self.branches = {}
        self.current_branch = "main"
        self._ensure_storage_path()
        self._load_state()

    def _ensure_storage_path(self):
        if not os.path.exists(self.storage_path):
            os.makedirs(self.storage_path, exist_ok=True)

    def _load_state(self):
        branches_file = os.path.join(self.storage_path, "branches.json")
        if os.path.exists(branches_file):
            try:
                with open(branches_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.current_branch = data.get("current_branch", "main")
                    for name, branch_data in data.get("branches", {}).items():
                        branch = Branch(
                            name=branch_data["name"],
                            branch_type=BranchType(branch_data["branch_type"]),
                            created_at=branch_data.get("created_at", ""),
                            created_by=branch_data.get("created_by", ""),
                            description=branch_data.get("description", ""),
                            parent_branch=branch_data.get("parent_branch", "main")
                        )
                        branch.commits = [self._dict_to_commit(c) for c in branch_data.get("commits", [])]
                        self.branches[name] = branch
            except Exception:
                pass

        if "main" not in self.branches:
            self.branches["main"] = Branch(
                name="main",
                branch_type=BranchType.MAIN,
                created_at=datetime.now().isoformat(),
                created_by="system",
                description="主分支"
            )

    def _save_state(self):
        branches_file = os.path.join(self.storage_path, "branches.json")
        data = {
            "current_branch": self.current_branch,
            "branches": {}
        }
        for name, branch in self.branches.items():
            data["branches"][name] = {
                "name": branch.name,
                "branch_type": branch.branch_type.value,
                "created_at": branch.created_at,
                "created_by": branch.created_by,
                "description": branch.description,
                "parent_branch": branch.parent_branch,
                "commits": [self._commit_to_dict(c) for c in branch.commits]
            }
        with open(branches_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def _generate_commit_id(self) -> str:
        timestamp = datetime.now().isoformat()
        return hashlib.md5(timestamp.encode()).hexdigest()[:12]

    def _commit_to_dict(self, commit: VersionCommit) -> dict:
        return {
            "commit_id": commit.commit_id,
            "parent_id": commit.parent_id,
            "version_number": commit.version_number,
            "action": commit.action.value,
            "message": commit.message,
            "author": commit.author,
            "timestamp": commit.timestamp,
            "diffs": [{"field_name": d.field_name, "old_value": d.old_value, "new_value": d.new_value, "change_type": d.change_type} for d in commit.diffs],
            "data_snapshot": commit.data_snapshot,
            "branch": commit.branch
        }

    def _dict_to_commit(self, data: dict) -> VersionCommit:
        return VersionCommit(
            commit_id=data["commit_id"],
            parent_id=data.get("parent_id"),
            version_number=data.get("version_number", 1),
            action=VersionAction(data.get("action", "update")),
            message=data.get("message", ""),
            author=data.get("author", ""),
            timestamp=data.get("timestamp", ""),
            diffs=[VersionDiff(**d) for d in data.get("diffs", [])],
            data_snapshot=data.get("data_snapshot", {}),
            branch=data.get("branch", "main")
        )

    def create_commit(self, data: dict, message: str, author: str = "user",
                     action: VersionAction = VersionAction.UPDATE) -> str:
        branch = self.branches.get(self.current_branch)
        if not branch:
            return None

        parent_commit = branch.commits[-1] if branch.commits else None
        commit_id = self._generate_commit_id()

        diffs = []
        if parent_commit:
            diffs = self._calculate_diff(parent_commit.data_snapshot, data)

        commit = VersionCommit(
            commit_id=commit_id,
            parent_id=parent_commit.commit_id if parent_commit else None,
            version_number=len(branch.commits) + 1,
            action=action,
            message=message,
            author=author,
            timestamp=datetime.now().isoformat(),
            diffs=diffs,
            data_snapshot=data.copy(),
            branch=self.current_branch
        )

        branch.commits.append(commit)
        self._save_state()
        self._save_commit_snapshot(commit)
        return commit_id

    def _calculate_diff(self, old_data: dict, new_data: dict) -> list:
        diffs = []
        all_keys = set(old_data.keys()).union(set(new_data.keys()))
        
        for key in all_keys:
            old_val = old_data.get(key)
            new_val = new_data.get(key)
            
            if key not in old_data:
                diffs.append(VersionDiff(field_name=key, new_value=str(new_val), change_type="added"))
            elif key not in new_data:
                diffs.append(VersionDiff(field_name=key, old_value=str(old_val), change_type="removed"))
            elif old_val != new_val:
                diffs.append(VersionDiff(field_name=key, old_value=str(old_val), new_value=str(new_val), change_type="modified"))
        
        return diffs

    def _save_commit_snapshot(self, commit: VersionCommit):
        commit_dir = os.path.join(self.storage_path, "commits")
        if not os.path.exists(commit_dir):
            os.makedirs(commit_dir, exist_ok=True)
        
        commit_file = os.path.join(commit_dir, f"{commit.commit_id}.json")
        with open(commit_file, 'w', encoding='utf-8') as f:
            json.dump(commit.data_snapshot, f, ensure_ascii=False, indent=2)

    def get_version_history(self, limit: int = 20) -> list:
        branch = self.branches.get(self.current_branch)
        if not branch:
            return []
        return branch.commits[-limit:]

    def get_commit(self, commit_id: str):
        for branch in self.branches.values():
            for commit in branch.commits:
                if commit.commit_id == commit_id:
                    return commit
        return None

    def compare_versions(self, commit_id1: str, commit_id2: str) -> list:
        commit1 = self.get_commit(commit_id1)
        commit2 = self.get_commit(commit_id2)
        
        if not commit1 or not commit2:
            return []
        
        return self._calculate_diff(commit1.data_snapshot, commit2.data_snapshot)

    def rollback_to(self, commit_id: str, author: str = "user"):
        target_commit = self.get_commit(commit_id)
        if not target_commit:
            return None
        
        return self.create_commit(
            target_commit.data_snapshot,
            f"回滚到版本 {commit_id}",
            author=author,
            action=VersionAction.ROLLBACK
        )

    def create_branch(self, name: str, branch_type: BranchType = BranchType.FEATURE,
                      description: str = "", created_by: str = "user"):
        if name in self.branches:
            return None
        
        parent_branch = self.branches.get(self.current_branch)
        if not parent_branch:
            return None
        
        new_branch = Branch(
            name=name,
            branch_type=branch_type,
            created_at=datetime.now().isoformat(),
            created_by=created_by,
            description=description,
            parent_branch=self.current_branch
        )
        
        new_branch.commits = parent_branch.commits.copy()
        self.branches[name] = new_branch
        self._save_state()
        return new_branch

    def switch_branch(self, name: str):
        if name in self.branches:
            self.current_branch = name
            self._save_state()
            return True
        return False

    def list_branches(self) -> list:
        return list(self.branches.values())

    def merge_branch(self, source_branch: str, target_branch: str = None,
                      author: str = "user"):
        target = target_branch or self.current_branch
        source = self.branches.get(source_branch)
        target_branch_obj = self.branches.get(target)
        
        if not source or not target_branch_obj:
            return None
        
        latest_source = source.commits[-1] if source.commits else None
        if not latest_source:
            return None
        
        old_branch = self.current_branch
        self.current_branch = target
        
        result = self.create_commit(
            latest_source.data_snapshot,
            f"合并分支 {source_branch} 到 {target}",
            author=author,
            action=VersionAction.MERGE
        )
        
        self.current_branch = old_branch
        return result

    def get_version_statistics(self) -> dict:
        total_commits = sum(len(b.commits) for b in self.branches.values())
        branch_count = len(self.branches)
        
        author_commits = {}
        for branch in self.branches.values():
            for commit in branch.commits:
                author = commit.author or "unknown"
                author_commits[author] = author_commits.get(author, 0) + 1
        
        return {
            "total_commits": total_commits,
            "branch_count": branch_count,
            "author_commits": author_commits,
            "current_branch": self.current_branch
        }
