@echo off
echo ============================================================
echo バレーボール動画解析プログラム - セットアップ
echo ============================================================
echo.

echo [1/3] OpenCVをインストールしています...
pip install opencv-python
echo.

echo [2/3] Ultralyticsをインストールしています...
pip install ultralytics
echo.

echo [3/3] インストール確認...
pip list | findstr "opencv ultralytics"
echo.

echo ============================================================
echo セットアップ完了！
echo 次のコマンドでプログラムを実行できます：
echo   python volleyball_analyzer.py
echo ============================================================
pause
