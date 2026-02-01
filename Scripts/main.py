# -*- coding: utf-8 -*-
from Models.member_model import MemberModel
from Logic.duty_selector import DutySelector
from Views.gui_view import GuiView  # GUIに変更
import sys

def main():
    # モデルとロジックの準備
    model = MemberModel()
    selector = DutySelector()
    
    # GUI起動
    app = GuiView(model, selector)
    app.start()

if __name__ == "__main__":
    main()
