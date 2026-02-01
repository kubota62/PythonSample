# -*- coding: utf-8 -*-
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime
from Models.member_model import Member

class GuiView:
    def __init__(self, model, selector):
        self.model = model
        self.selector = selector
        self.root = tk.Tk()
        self.root.title("掃除当番選出アプリ (Final)")
        self.root.geometry("800x650")
        
        self.font_std = ("Meiryo", 10)
        
        style = ttk.Style()
        style.configure("TButton", padding=6, font=self.font_std)
        style.configure("TLabel", font=self.font_std)
        style.configure("Treeview.Heading", font=("Meiryo", 10, "bold"))
        style.configure("Treeview", font=self.font_std)

        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(expand=True, fill='both', padx=10, pady=10)
        
        self.create_execution_tab()
        self.create_member_tab()
        
    def create_member_tab(self):
        frame = ttk.Frame(self.notebook, padding=10)
        self.notebook.add(frame, text="メンバー設定")
        
        # CSV
        csv_frame = ttk.LabelFrame(frame, text="CSV連携", padding=10)
        csv_frame.pack(fill='x', pady=5)
        ttk.Button(csv_frame, text="CSVインポート", command=self.import_csv_action).pack(side='left', padx=5)
        ttk.Button(csv_frame, text="CSVエクスポート", command=self.export_csv_action).pack(side='left', padx=5)

        # フォーム
        input_frame = ttk.LabelFrame(frame, text="編集", padding=10)
        input_frame.pack(fill='x', pady=5)
        
        ttk.Label(input_frame, text="名前:").grid(row=0, column=0, padx=5, sticky='e')
        self.ent_name = ttk.Entry(input_frame, width=20)
        self.ent_name.grid(row=0, column=1, padx=5, sticky='w')
        
        ttk.Label(input_frame, text="フロア:").grid(row=0, column=2, padx=5, sticky='e')
        self.cb_floor = ttk.Combobox(input_frame, values=["3F", "2F"], width=5, state="readonly")
        self.cb_floor.current(0)
        self.cb_floor.grid(row=0, column=3, padx=5, sticky='w')
        
        self.var_leader = tk.BooleanVar()
        self.chk_leader = ttk.Checkbutton(input_frame, text="リーダー", variable=self.var_leader)
        self.chk_leader.grid(row=0, column=4, padx=10, sticky='w')
        
        btn_frame = ttk.Frame(input_frame)
        btn_frame.grid(row=1, column=0, columnspan=5, pady=10)
        ttk.Button(btn_frame, text="追加 / 更新", command=self.upsert_member).pack(side='left', padx=5)
        ttk.Button(btn_frame, text="削除", command=self.delete_member).pack(side='left', padx=5)
        ttk.Button(btn_frame, text="クリア", command=self.clear_form).pack(side='left', padx=5)

        # リスト
        list_frame = ttk.Frame(frame)
        list_frame.pack(expand=True, fill='both', pady=5)
        
        columns = ("name", "floor", "role")
        self.tree = ttk.Treeview(list_frame, columns=columns, show="headings", selectmode="browse")
        
        # ヘッダー設定（クリックでソート）
        self.tree.heading("name", text="名前", command=lambda: self.sort_column("name", False))
        self.tree.heading("floor", text="所属", command=lambda: self.sort_column("floor", False))
        self.tree.heading("role", text="役割", command=lambda: self.sort_column("role", False))
        
        self.tree.column("name", width=150)
        self.tree.column("floor", width=50, anchor='center')
        self.tree.column("role", width=80, anchor='center')
        
        scroll = ttk.Scrollbar(list_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scroll.set)
        
        self.tree.pack(side='left', expand=True, fill='both')
        scroll.pack(side='right', fill='y')
        self.tree.bind("<<TreeviewSelect>>", self.on_select_member)
        
        self.refresh_list()

    def create_execution_tab(self):
        frame = ttk.Frame(self.notebook, padding=10)
        self.notebook.add(frame, text="当番表作成")
        
        # 1. 上部コントロールパネル (Top)
        ctrl_frame = ttk.Frame(frame)
        ctrl_frame.pack(side='top', fill='x', pady=10)
        
        now = datetime.now()
        years = [now.year - 1, now.year, now.year + 1]
        
        ttk.Label(ctrl_frame, text="開始年月:").pack(side='left')
        self.cb_year = ttk.Combobox(ctrl_frame, values=years, width=6, state="readonly")
        self.cb_year.set(now.year)
        self.cb_year.pack(side='left', padx=5)
        
        self.cb_month = ttk.Combobox(ctrl_frame, values=list(range(1, 13)), width=4, state="readonly")
        self.cb_month.set(now.month)
        self.cb_month.pack(side='left', padx=5)
        
        ttk.Label(ctrl_frame, text="開始週:").pack(side='left', padx=5)
        self.cb_weeks = ttk.Combobox(ctrl_frame, values=[f"第{i}週" for i in range(1, 6)], width=6, state="readonly")
        self.cb_weeks.current(0)
        self.cb_weeks.pack(side='left', padx=5)
        
        ttk.Button(ctrl_frame, text="作成", command=self.run_process).pack(side='left', padx=20)
        
        # 2. 下部ボタンエリア (Bottom) - 先に配置して場所を確保
        btn_box = ttk.Frame(frame)
        btn_box.pack(side='bottom', fill='x', pady=5)
        ttk.Button(btn_box, text="結果をCSV保存", command=self.save_result_csv).pack(side='right', padx=5)
        ttk.Button(btn_box, text="コピー", command=self.copy_result).pack(side='right', padx=5)

        # 3. 中央結果表示エリア (Remaining Space)
        # スクロールバーとテキストは残りの領域を埋める
        self.txt_result = tk.Text(frame, font=self.font_std, state='disabled', bg="#f0f0f0")
        scroll = ttk.Scrollbar(frame, orient="vertical", command=self.txt_result.yview)
        self.txt_result.configure(yscrollcommand=scroll.set)
        
        scroll.pack(side="right", fill="y")
        self.txt_result.pack(side="left", expand=True, fill='both', pady=5)

    # --- Sorting ---
    def sort_column(self, col, reverse):
        """Treeviewのソート処理"""
        l = [(self.tree.set(k, col), k) for k in self.tree.get_children('')]
        l.sort(reverse=reverse)

        for index, (val, k) in enumerate(l):
            self.tree.move(k, '', index)

        # 次回のために反転フラグを更新して再バインド
        self.tree.heading(col, command=lambda: self.sort_column(col, not reverse))

    # --- Actions ---
    def refresh_list(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        members = self.model.get_all_members()
        for m in members:
            role = "リーダー" if m.is_leader else "メンバー"
            self.tree.insert("", "end", values=(m.name, m.floor, role))

    def run_process(self):
        try:
            year = int(self.cb_year.get())
            month = int(self.cb_month.get())
            
            # "第N週" から N を取り出す
            weeks_str = self.cb_weeks.get()
            start_week_index = 1
            if "第" in weeks_str and "週" in weeks_str:
                start_week_index = int(weeks_str.replace("第", "").replace("週", ""))
            
            self.model._load_members()
            members = self.model.get_all_members()
            
            # 全員一巡ロジック呼び出し
            self.current_schedule = self.selector.generate_full_rotation_schedule(members, year, month, start_week_index=start_week_index)
            self.show_results(self.current_schedule)
            
        except ValueError as e:
            messagebox.showerror("エラー", str(e))
        except Exception as e:
            messagebox.showerror("予期せぬエラー", str(e))

    def show_results(self, schedule):
        self.txt_result.configure(state='normal')
        self.txt_result.delete("1.0", "end")
        
        if not schedule:
            self.txt_result.insert("1.0", "メンバーがいないか、生成できませんでした。")
            self.txt_result.configure(state='disabled')
            return
            
        # 開始・終了日の取得など
        sorted_dates = sorted(schedule.keys())
        start_date = sorted_dates[0]
        end_date = sorted_dates[-1]
        
        text = f"=== 掃除当番表 ({start_date.strftime('%Y/%m')} ～ {end_date.strftime('%Y/%m')}) ===\n"
        text += f"総割り当て回数: {len(schedule)}週\n\n"
        
        for date in sorted_dates:
            s = schedule[date]
            text += f"【{date.strftime('%Y-%m-%d (%a)')}】\n"
            
            def fmt(m):
                prefix = "★" if m.is_leader else ""
                return f"{prefix}{m.name}"
            
            names_3f = [fmt(m) for m in s["3F"]]
            names_2f = [fmt(m) for m in s["2F"]]
            
            text += f"  🏢 3F: {', '.join(names_3f)}\n"
            text += f"  🏠 2F: {', '.join(names_2f)}\n"
            text += "-" * 40 + "\n"
        
        self.txt_result.insert("1.0", text)
        self.txt_result.configure(state='disabled')

    # (以下、共通機能は変更なしだが省略せず記述)
    def import_csv_action(self):
        path = filedialog.askopenfilename(filetypes=[("CSVファイル", "*.csv")])
        if path:
            success, msg = self.model.import_csv(path)
            if success:
                messagebox.showinfo("成功", msg)
                self.refresh_list()
            else:
                messagebox.showerror("エラー", msg)

    def export_csv_action(self):
        path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSVファイル", "*.csv")])
        if path:
            success, msg = self.model.export_csv(path)
            if success:
                messagebox.showinfo("成功", msg)
            else:
                messagebox.showerror("エラー", msg)

    def save_result_csv(self):
        if not hasattr(self, 'current_schedule') or not self.current_schedule:
            messagebox.showwarning("注意", "まずは作成実行を行ってください")
            return
        path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV", "*.csv")])
        if path:
            try:
                import csv
                with open(path, "w", encoding="utf-8-sig", newline="") as f:
                    writer = csv.writer(f)
                    writer.writerow(["Date", "Floor", "Name", "Role"])
                    schedule = self.current_schedule
                    for date in sorted(schedule.keys()):
                        date_str = date.strftime('%Y-%m-%d')
                        for m in schedule[date]["3F"]:
                            writer.writerow([date_str, "3F", m.name, "Leader" if m.is_leader else ""])
                        for m in schedule[date]["2F"]:
                            writer.writerow([date_str, "2F", m.name, "Leader" if m.is_leader else ""])
                messagebox.showinfo("成功", "保存しました")
            except Exception as e:
                messagebox.showerror("エラー", str(e))

    def copy_result(self):
        text = self.txt_result.get("1.0", "end")
        self.root.clipboard_clear()
        self.root.clipboard_append(text)
        messagebox.showinfo("コピー", "コピーしました")

    def clear_form(self):
        self.ent_name.delete(0, 'end')
        self.cb_floor.current(0)
        self.var_leader.set(False)
        if self.tree.selection():
            self.tree.selection_remove(self.tree.selection())

    def on_select_member(self, event):
        selected = self.tree.selection()
        if not selected: return
        values = self.tree.item(selected[0])['values']
        self.ent_name.delete(0, 'end')
        self.ent_name.insert(0, values[0])
        self.cb_floor.set(values[1])
        # values[2] は "リーダー" or "メンバー"
        self.var_leader.set(values[2] == "リーダー")

    def upsert_member(self):
        name = self.ent_name.get().strip()
        if not name: return
        floor = self.cb_floor.get()
        is_leader = self.var_leader.get()
        new_mem = Member(name, floor, is_leader)
        current_members = self.model.get_all_members()
        exists = any(m.name == name for m in current_members)
        if exists:
            self.model.update_member(name, new_mem)
        else:
            self.model.add_member(new_mem)
        self.refresh_list()
        self.clear_form()

    def delete_member(self):
        selected = self.tree.selection()
        if not selected: return
        name = self.tree.item(selected[0])['values'][0]
        if messagebox.askyesno("確認", f"削除しますか？: {name}"):
            self.model.remove_member(name)
            self.refresh_list()
            self.clear_form()

    def start(self):
        self.root.mainloop()
