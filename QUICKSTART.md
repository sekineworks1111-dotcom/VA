# バレーボール動画解析プログラム - クイックスタートガイド

## 🚀 最速で始める3ステップ

### ステップ1: ライブラリをインストール

**setup.bat** をダブルクリックして実行してください。

または、コマンドプロンプトで以下を実行：

```bash
cd c:\Users\freem\kaihatsuyou\VA
setup.bat
```

### ステップ2: プログラムを実行

コマンドプロンプトで以下を実行：

```bash
cd c:\Users\freem\kaihatsuyou\VA
python volleyball_analyzer.py
```

### ステップ3: 結果を確認

同じフォルダに **volleyball_analyzed.mp4** が作成されます。

---

## ⚙️ 境界線の調整

チーム判別がうまくいかない場合：

1. **volleyball_analyzer.py** をメモ帳で開く
2. **8行目** の数値を変更：
   ```python
   NET_POSITION_Y = 400  # この数値を変更（300〜600が目安）
   ```
3. 保存して再実行

---

## 📁 ファイル構成

```
c:\Users\freem\kaihatsuyou\VA\
├── volleyball_analyzer.py      # メインプログラム
├── PXL_20260211_043954993.mp4  # 入力動画（準備済み✓）
├── setup.bat                   # セットアップスクリプト
├── QUICKSTART.md              # このファイル
└── README.md                  # 詳細ガイド
```

---

## 🎨 表示内容

- **黄色い線**: ネット位置（境界線）
- **青い枠**: Team A（味方）の選手
- **赤い枠**: Team B（敵）の選手
- **ラベル**: チーム名 + 追跡ID

---

## ❓ 問題が起きたら

詳しい説明は **README.md** を参照してください。
