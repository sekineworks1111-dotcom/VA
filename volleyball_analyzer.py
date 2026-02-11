"""
バレーボール試合動画解析プログラム
YOLOv8を使用して選手を検知し、顔検出とサイズでチームを判別します
"""

import cv2
from ultralytics import YOLO
import numpy as np

# ========================================
# 設定パラメータ（ここで調整可能）
# ========================================
INPUT_VIDEO = "PXL_20260211_043954993.mp4"  # 入力動画ファイル名
OUTPUT_VIDEO = "volleyball_analyzed.mp4"  # 出力動画ファイル名

# チーム判別の閾値
SIZE_THRESHOLD = 15000  # バウンディングボックスの面積閾値（ピクセル²）
FACE_CONFIDENCE_THRESHOLD = 0.3  # 顔検出の信頼度閾値

# 色設定（BGR形式）
COLOR_TEAM_A = (255, 0, 0)  # Team A（味方・手前・大きい・顔見えない）= 青色
COLOR_TEAM_B = (0, 0, 255)  # Team B（敵・奥・小さい・顔見える）= 赤色


def analyze_volleyball_video():
    """
    バレーボール動画を解析し、選手を検知してチーム別に色分け表示
    顔検出とサイズを組み合わせてチーム判別
    """
    
    # YOLOv8モデルの読み込み
    print("YOLOv8モデルを読み込んでいます...")
    person_model = YOLO('yolov8n.pt')  # 人物検知用
    
    # 顔検出用のHaar Cascade分類器を読み込み
    print("顔検出モデルを読み込んでいます...")
    face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
    
    # 動画ファイルを開く
    print(f"動画ファイルを開いています: {INPUT_VIDEO}")
    cap = cv2.VideoCapture(INPUT_VIDEO)
    
    if not cap.isOpened():
        print(f"エラー: 動画ファイル '{INPUT_VIDEO}' を開けませんでした")
        return
    
    # 動画の情報を取得
    fps = int(cap.get(cv2.CAP_PROP_FPS))
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    
    print(f"動画情報: {width}x{height}, {fps}fps, 総フレーム数: {total_frames}")
    print(f"判別方法: 顔検出 + サイズ（閾値: {SIZE_THRESHOLD}px²）")
    
    # 出力動画の設定
    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    out = cv2.VideoWriter(OUTPUT_VIDEO, fourcc, fps, (width, height))
    
    frame_count = 0
    
    print("動画解析を開始します...")
    
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        
        frame_count += 1
        
        # 進捗表示（10フレームごと）
        if frame_count % 10 == 0:
            progress = (frame_count / total_frames) * 100
            print(f"処理中: {frame_count}/{total_frames} フレーム ({progress:.1f}%)")
        
        # YOLOv8で人物検知
        results = person_model.predict(frame, classes=[0], verbose=False)
        # classes=[0] は「人物」クラスのみを検知
        
        # グレースケール変換（顔検出用）
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        
        # 検知結果を処理
        if results[0].boxes is not None and len(results[0].boxes) > 0:
            boxes = results[0].boxes
            
            for box in boxes:
                # バウンディングボックスの座標を取得
                x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                x1, y1, x2, y2 = int(x1), int(y1), int(x2), int(y2)
                
                # バウンディングボックスのサイズを計算
                box_width = x2 - x1
                box_height = y2 - y1
                box_area = box_width * box_height
                
                # 選手の領域を切り出し
                person_roi = frame[max(0, y1):min(height, y2), max(0, x1):min(width, x2)]
                person_gray = gray[max(0, y1):min(height, y2), max(0, x1):min(width, x2)]
                
                # 顔検出
                has_face = False
                if person_gray.size > 0:
                    faces = face_cascade.detectMultiScale(
                        person_gray,
                        scaleFactor=1.1,
                        minNeighbors=3,
                        minSize=(20, 20)
                    )
                    has_face = len(faces) > 0
                
                # チーム判別ロジック
                # 1. サイズが大きい → Team A の可能性が高い
                # 2. 顔が見える → Team B の可能性が高い
                # 両方の情報を組み合わせて判定
                
                size_score = 1 if box_area > SIZE_THRESHOLD else -1  # 大きい=+1, 小さい=-1
                face_score = -1 if has_face else 1  # 顔見える=-1, 見えない=+1
                
                # 総合スコア（正=Team A, 負=Team B）
                total_score = size_score + face_score
                
                if total_score > 0:
                    # Team A（手前・大きい・顔見えない）
                    team_name = "Team A"
                    color = COLOR_TEAM_A
                else:
                    # Team B（奥・小さい・顔見える）
                    team_name = "Team B"
                    color = COLOR_TEAM_B
                
                # バウンディングボックスを描画
                cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
                
                # デバッグ情報を含むラベル
                label = f"{team_name}"
                debug_info = f"Size:{box_area} Face:{has_face}"
                
                # ラベルの背景を描画
                (text_width, text_height), _ = cv2.getTextSize(
                    label, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2)
                cv2.rectangle(frame, (x1, y1 - text_height - 10), 
                            (x1 + text_width, y1), color, -1)
                
                # ラベルを描画
                cv2.putText(frame, label, (x1, y1 - 5), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
                
                # デバッグ情報を描画（小さく）
                cv2.putText(frame, debug_info, (x1, y2 + 15), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.4, color, 1)
        
        # 判別方法の説明を画面に表示
        info_text = "Team A: Large + No Face | Team B: Small + Face Visible"
        cv2.putText(frame, info_text, (10, 30), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        
        # フレームを出力動画に書き込み
        out.write(frame)
    
    # リソースを解放
    cap.release()
    out.release()
    
    print(f"\n解析完了！")
    print(f"出力ファイル: {OUTPUT_VIDEO}")
    print(f"処理フレーム数: {frame_count}")
    print(f"\n判別方法:")
    print(f"  - Team A（青）: 選手が大きく、顔が見えにくい（手前）")
    print(f"  - Team B（赤）: 選手が小さく、顔が見える（奥）")


if __name__ == "__main__":
    print("=" * 60)
    print("バレーボール試合動画解析プログラム")
    print("=" * 60)
    analyze_volleyball_video()
    print("=" * 60)
