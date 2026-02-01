# -*- coding: utf-8 -*-
import random
import calendar
from datetime import datetime, timedelta

class DutySelector:
    @staticmethod
    def _generate_fridays(start_year, start_month, start_week_index=1):
        """
        指定年月から開始して、無限に金曜日を生成するジェネレータ。
        start_week_index: その月の第何金曜日からスタートするか (1-based)。
        """
        curr_year = start_year
        curr_month = start_month
        is_first_month = True
        
        while True:
            cal = calendar.Calendar()
            # その月の金曜日を全てリストアップ
            fridays = []
            for day in cal.itermonthdates(curr_year, curr_month):
                if day.month == curr_month and day.weekday() == 4:
                    fridays.append(day)
            
            fridays = sorted(fridays)
            
            # 最初の月の場合、開始週以前をスキップ
            if is_first_month:
                start_idx = start_week_index - 1
                if start_idx < len(fridays):
                    fridays = fridays[start_idx:]
                else:
                    # 指定週が存在しない（例: 第5金曜日がない）場合はその月はスキップ
                    fridays = []
                is_first_month = False

            for f in fridays:
                yield f
            
            # 翌月へ
            if curr_month == 12:
                curr_year += 1
                curr_month = 1
            else:
                curr_month += 1

    @staticmethod
    def _pick_member_with_fallback(primary_pool, secondary_source, count, condition_func=None):
        """
        primary_pool から条件に合う人を優先的に count人 選ぶ。
        足りなければ secondary_source (プール外の人、つまり次周の人など) から補充する。
        """
        selected = []
        
        # 1. Primary Poolから条件合致者を探す
        if condition_func:
            matching = [m for m in primary_pool if condition_func(m)]
            # ここでは前から順に取る（ランダム性はpool自体がシャッフル済みであることを前提とする）
            
            # 条件に合う人を優先確保
            for m in matching:
                if len(selected) >= count: break
                selected.append(m)
                primary_pool.remove(m)

        # 2. Primary Poolから条件不問で埋める
        while len(selected) < count and primary_pool:
            m = primary_pool.pop(0) # 前から取る
            selected.append(m)

        # 3. それでも足りなければ Secondary Source (補充) から取る
        if len(selected) < count:
            needed = count - len(selected)
            # 補充元をシャッフルしたコピーを作る
            replenish_pool = list(secondary_source)
            random.shuffle(replenish_pool)
            
            # 補充ロジックも条件考慮すべきだが、複雑になるのでここでは単純補充とする
            # あるいは再帰的に呼び出すことも考えられるが、無限ループ怖いのでシンプルに。
            
            # 補充プールから適当に取る
            for _ in range(needed):
                if not replenish_pool: break # そもそも総人数が足りない異常事態
                selected.append(replenish_pool.pop(0))
        
        return selected

    @staticmethod
    def generate_full_rotation_schedule(all_members, start_year, start_month, start_week_index=1, count_3f=4, count_2f=3):
        """
        全員が一巡するまでスケジュールを作成する。
        start_week_index: 開始月の第何週（金曜日）から始めるか
        """
        schedule = {}
        total_members = len(all_members)
        if total_members == 0:
            return {}

        # 1. 作業用プール（ここから人が減っていく）
        pool = list(all_members)
        random.shuffle(pool)
        
        # 2. 金曜日ジェネレータ
        friday_gen = DutySelector._generate_fridays(start_year, start_month, start_week_index)

        # 全員使い切るまでループ (poolが空になるまで)
        
        while pool:
            current_date = next(friday_gen)
            
            # --- 3F 選出 ---
            members_3f = []

            # 3Fリーダー
            l3 = DutySelector._pick_from_pool(pool, lambda m: m.is_leader and m.floor == "3F")
            if not l3: l3 = DutySelector._pick_from_pool(pool, lambda m: m.is_leader)
            
            # 補充
            if not l3:
                l3 = DutySelector._pick_from_source(all_members, lambda m: m.is_leader)
            
            if l3: members_3f.append(l3)
            
            # 3メンバー
            while len(members_3f) < count_3f:
                m = DutySelector._pick_from_pool(pool, lambda x: x.floor == "3F")
                if not m: m = DutySelector._pick_from_pool(pool)
                if not m: m = DutySelector._pick_from_source(all_members)
                
                if m not in members_3f:
                    members_3f.append(m)

            # --- 2F 選出 ---
            members_2f = []
            
            # 2Fリーダー
            cond_l2 = lambda m: m.is_leader and m.floor == "2F"
            l2 = DutySelector._pick_from_pool(pool, cond_l2)
            if not l2: l2 = DutySelector._pick_from_pool(pool, lambda m: m.is_leader)
            if not l2: l2 = DutySelector._pick_from_source(all_members, lambda m: m.is_leader, exclude=members_3f)
            
            if l2: members_2f.append(l2)

            # 2Fメンバー
            while len(members_2f) < count_2f:
                m = DutySelector._pick_from_pool(pool, lambda x: x.floor == "2F")
                if not m: m = DutySelector._pick_from_pool(pool)
                if not m: m = DutySelector._pick_from_source(all_members, exclude=members_3f+members_2f)
                
                if m and m not in members_2f and m not in members_3f:
                    members_2f.append(m)

            schedule[current_date] = {
                "3F": members_3f,
                "2F": members_2f
            }

            # ループ終了条件: poolが空になったら終了
            if not pool:
                break
                
        return schedule
                
        return schedule

    # --- Helper Methods ---
    @staticmethod
    def _pick_from_pool(pool, condition=None):
        """プールから条件に合う人を一人取り出して消す。いなければNone"""
        if not pool: return None
        if condition:
            for i, m in enumerate(pool):
                if condition(m):
                    return pool.pop(i)
        return pool.pop(0)

    @staticmethod
    def _pick_from_source(all_members, condition=None, exclude=[]):
        """プール外（全メンバー）からランダムに一人選ぶ（プールは減らさない）。excludeリストに含まれる人は避ける"""
        # 条件に合い、かつexcludeに含まれていない人
        candidates = [m for m in all_members if m not in exclude]
        if condition:
            candidates = [m for m in candidates if condition(m)]
        
        if not candidates:
            # 除外リストが厳しすぎる場合は、除外を無視してでも探す（エラー回避）
            candidates = [m for m in all_members if condition(m)] if condition else all_members
        
        if not candidates: return None
        return random.choice(candidates)
