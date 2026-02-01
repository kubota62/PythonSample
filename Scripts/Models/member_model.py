# -*- coding: utf-8 -*-
import json
import os
import csv

class Member:
    """メンバー単体のデータを表すクラス"""
    def __init__(self, name, floor="3F", is_leader=False):
        self.name = name
        self.floor = floor  # "2F" or "3F"
        self.is_leader = is_leader

    def to_dict(self):
        return {
            "name": self.name,
            "floor": self.floor,
            "is_leader": self.is_leader
        }

    @staticmethod
    def from_dict(data):
        return Member(data.get("name"), data.get("floor", "3F"), data.get("is_leader", False))

class MemberModel:
    """名簿データを管理するモデル（JSON形式）"""
    
    def __init__(self, file_path="members.json"):
        self.file_path = file_path
        self.members = []
        self._load_members()

    def _load_members(self):
        """ファイルからメンバーを読み込む。古い形式(txt)があれば移行する。"""
        self.members = []
        
        # JSONがあれば優先
        if os.path.exists(self.file_path):
            try:
                with open(self.file_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    self.members = [Member.from_dict(d) for d in data]
                return
            except Exception:
                pass # 読み込み失敗時は空で続行
        
        # JSONがなくテキストファイルがあれば移行（デフォルトは3F, リーダー・False）
        txt_path = "members.txt"
        if os.path.exists(txt_path):
            with open(txt_path, "r", encoding="utf-8") as f:
                names = [line.strip() for line in f if line.strip()]
                self.members = [Member(name) for name in names]
            # 即座にJSON化して保存
            self.save_members()

    def save_members(self):
        """現在のメンバーをJSONファイルに保存する"""
        data = [m.to_dict() for m in self.members]
        with open(self.file_path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=4)

    def add_member(self, member):
        """メンバーを追加 (同名は上書きしない)"""
        # 単純な名前チェック
        if any(m.name == member.name for m in self.members):
            return False
        self.members.append(member)
        self.save_members()
        return True

    def remove_member(self, name):
        """名前で削除"""
        initial_count = len(self.members)
        self.members = [m for m in self.members if m.name != name]
        if len(self.members) < initial_count:
            self.save_members()
            return True
        return False

    def import_csv(self, csv_filepath):
        """CSVファイルからメンバーを一括読み込み（既存データはクリアされます）"""
        new_members = []
        try:
            with open(csv_filepath, "r", encoding="utf-8-sig") as f: # Excel対応でBOM付きも考慮
                reader = csv.DictReader(f)
                
                # ヘッダーチェック（簡易）
                if not reader.fieldnames or "Name" not in reader.fieldnames:
                    # ヘッダーなしCSVの場合のフォールバックなどを検討しても良いが、
                    # 今回は規定フォーマット(Name, Floor, IsLeader)を期待する
                    pass

                for row in reader:
                    # カラム名は大文字小文字を許容するか、固定にするか
                    # ここでは Name, Floor, IsLeader を想定
                    name = row.get("Name") or row.get("name")
                    if not name: continue
                    
                    floor = row.get("Floor") or row.get("floor") or "3F"
                    
                    is_leader_str = row.get("IsLeader") or row.get("is_leader") or "False"
                    is_leader = is_leader_str.lower() in ("true", "1", "yes")
                    
                    new_members.append(Member(name, floor, is_leader))
            
            self.members = new_members
            self.save_members()
            return True, f"{len(new_members)}名をインポートしました。"
        except Exception as e:
            return False, str(e)

    def export_csv(self, csv_filepath):
        """現在のメンバーをCSVに書き出し"""
        try:
            with open(csv_filepath, "w", encoding="utf-8-sig", newline="") as f:
                writer = csv.writer(f)
                writer.writerow(["Name", "Floor", "IsLeader"])
                for m in self.members:
                    writer.writerow([m.name, m.floor, m.is_leader])
            return True, "エクスポート完了"
        except Exception as e:
            return False, str(e)


    def get_all_members(self):
        return self.members
