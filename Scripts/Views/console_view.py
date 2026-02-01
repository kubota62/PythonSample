# -*- coding: utf-8 -*-
from datetime import datetime

class ConsoleView:
    @staticmethod
    def show_menu():
        print("\n=== 掃除当番選出アプリ ===")
        print("1. メンバー一覧を表示")
        print("2. 1ヶ月分の当番表を作成")
        print("3. 終了")
        return input("選択: ")

    @staticmethod
    def show_members(members):
        print("\n--- メンバー ---")
        print(", ".join(members) if members else "なし")

    @staticmethod
    def input_year_month():
        print("例: 2024/02 (空欄で今月)")
        val = input("年月: ").strip()
        if not val:
            now = datetime.now()
            return now.year, now.month
        try:
            for fmt in ("%Y/%m", "%Y-%m", "%Y%m"):
                try:
                    dt = datetime.strptime(val, fmt)
                    return dt.year, dt.month
                except ValueError:
                    continue
            raise ValueError
        except ValueError:
            return None, None

    @staticmethod
    def show_monthly_results(year, month, schedule):
        print(f"\n🗓️ {year}年{month}月の当番表")
        for date in sorted(schedule.keys()):
            s = schedule[date]
            print(f"{date.strftime('%Y-%m-%d (%a)')}")
            print(f"  3F: {', '.join(s['3F'])}")
            print(f"  2F: {', '.join(s['2F'])}")

    @staticmethod
    def show_error(message):
        print(f"エラー: {message}")
