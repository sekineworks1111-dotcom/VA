"""
バレーボール試合動画解析プログラム
YOLOv8を使用して選手を検知し、座標ベースでチームを判別します
"""

import cv2
from ultralytics import YOLO
import numpy as np

# ========================================
# 設定パラメータ（ここで調整可能）
# ========================================
NET_POSITION_Y = 400  # ネットの位置（Y座標）- この値を調整してチーム判別の境界線を変更できます
INPUT_VIDEO = "PXL_20260211_043954993.mp4"  # 入力動画ファイル名
OUTPUT_VIDEO = "volleyball_analyzed.mp4"  # 出力動画ファイル名

# 色設定（BGR形式）
COLOR_TEAM_A = (255, 0, 0)  # Team A（味方）= 青色
COLOR_TEAM_B = (0, 0, 255)  # Team B（敵）= 赤色
COLOR_NET_LINE = (0, 255, 255)  # 境界線 = 黄色


def analyze_volleyball_video():
    """
    バレーボール動画を解析し、選手を検知してチーム別に色分け表示
    """
    
    # YOLOv8モデルの読み込み（人物検知用）
    print("YOLOv8モデルを読み込んでいます...")
    model = YOLO('yolov8n.pt')  # nanoモデル（軽量版）を使用
    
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
    print(f"境界線位置（NET_POSITION_Y）: {NET_POSITION_Y}")
    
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
        
        # YOLOv8で人物検知（track=Trueで追跡IDを取得）
        results = model.track(frame, persist=True, classes=[0], verbose=False)
        # classes=[0] は「人物」クラスのみを検知
        
        # 境界線（ネット位置）を描画
        cv2.line(frame, (0, NET_POSITION_Y), (width, NET_POSITION_Y), 
                COLOR_NET_LINE, 2)
        
        # テキスト表示：境界線の説明
        cv2.putText(frame, f"Net Position (Y={NET_POSITION_Y})", 
                   (10, NET_POSITION_Y - 10), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, COLOR_NET_LINE, 2)
        
        # 検知結果を処理
        if results[0].boxes is not None and len(results[0].boxes) > 0:
            boxes = results[0].boxes
            
            for box in boxes:
                # バウンディングボックスの座標を取得
                x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                x1, y1, x2, y2 = int(x1), int(y1), int(x2), int(y2)
                
                # 足元の位置（バウンディングボックスの下端）
                foot_y = y2
                
                # チーム判別：足元のY座標で判定
                if foot_y < NET_POSITION_Y:
                    # 境界線より上（画面奥）= Team B（敵）
                    team_name = "Team B"
                    color = COLOR_TEAM_B
                else:
                    # 境界線より下（画面手前）= Team A（味方）
                    team_name = "Team A"
                    color = COLOR_TEAM_A
                
                # 追跡IDを取得（存在する場合）
                track_id = int(box.id[0]) if box.id is not None else -1
                
                # バウンディングボックスを描画
                cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
                
                # ラベルテキスト（チーム名 + ID）
                label = f"{team_name} ID:{track_id}"
                
                # テキストの背景を描画（見やすくするため）
                (text_width, text_height), _ = cv2.getTextSize(
                    label, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2)
                cv2.rectangle(frame, (x1, y1 - text_height - 10), 
                            (x1 + text_width, y1), color, -1)
                
                # テキストを描画
                cv2.putText(frame, label, (x1, y1 - 5), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        
        # フレームを出力動画に書き込み
        out.write(frame)
    
    # リソースを解放
    cap.release()
    out.release()
    
    print(f"\n解析完了！")
    print(f"出力ファイル: {OUTPUT_VIDEO}")
    print(f"処理フレーム数: {frame_count}")


if __name__ == "__main__":
    print("=" * 60)
    print("バレーボール試合動画解析プログラム")
    print("=" * 60)
    analyze_volleyball_video()
    print("=" * 60)
