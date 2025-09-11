import serial
import time
# PillowとMatplotlibは不要になるため、コメントアウトまたは削除してもOK
# from PIL import Image
# import matplotlib.pyplot as plt

# --- 設定項目 ---
SERIAL_PORT = 'COM12' 
BAUD_RATE = 115200
IMAGE_WIDTH = 320
IMAGE_HEIGHT = 240
# --- 設定項目ここまで ---

print(f"シリアルポート {SERIAL_PORT} を待機中...")

try:
    with serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=5) as ser:
        print(f"接続成功。")
        
        ready_message = ser.readline().decode('utf-8', errors='ignore').strip()
        print(f"Pico: {ready_message}")
        
        print("キャプチャ開始信号 'C' を送信します...")
        ser.write(b'C')
        time.sleep(0.1)
        
        while True:
            line = ser.readline().decode('utf-8', errors='ignore').strip()
            if line == "---FRAME_START---":
                break
        
        print("フレーム受信開始...")
        
        hex_data_stream = []
        while True:
            line = ser.readline().decode('utf-8', errors='ignore').strip()
            if line == "---FRAME_END---":
                break
            # 空行は無視する
            if line:
                byte_values = [int(h, 16) for h in line.split()]
                hex_data_stream.extend(byte_values)

        print(f"フレーム受信完了。合計 {len(hex_data_stream)} バイト")
        
        expected_size = IMAGE_WIDTH * IMAGE_HEIGHT * 2
        actual_size = len(hex_data_stream)
        
        # --- ▼▼▼ ここからロジックを変更 ▼▼▼ ---

        final_image_data = None

        if actual_size == expected_size:
            print("データサイズは正常です。")
            final_image_data = bytes(hex_data_stream)

        elif actual_size < expected_size:
            missing_bytes = expected_size - actual_size
            print(f"警告: データが {missing_bytes} バイト不足しています。不足分を黒(0x00)で補います。")
            
            # 受け取ったデータをバイトに変換
            received_data = bytes(hex_data_stream)
            
            # 不足分の黒ピクセルデータを作成 (すべて0で埋める)
            padding_data = bytes(missing_bytes)
            
            # 実際のデータと不足分データを結合
            final_image_data = received_data + padding_data
        
        else: # actual_size > expected_size
            print(f"エラー: データが期待値より {actual_size - expected_size} バイト多くなっています。処理を中断します。")

        # 最終的なデータが生成されていれば、ファイルに書き込む
        if final_image_data:
            output_filename = 'image_data.bin'
            try:
                with open(output_filename, 'wb') as f:
                    f.write(final_image_data)
                
                print(f"バイナリデータを {output_filename} として保存しました。")
                print(f"ファイルサイズ: {len(final_image_data)} バイト (期待値: {expected_size} バイト)")

            except Exception as e:
                print(f"バイナリファイルの保存中にエラーが発生しました: {e}")
        
        # --- ▲▲▲ 変更ここまで ▲▲▲ ---

except Exception as e:
    print(f"エラーが発生しました: {e}")