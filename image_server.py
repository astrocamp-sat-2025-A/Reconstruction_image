from PIL import Image
import os

# --- ▼設定項目▼ ---
# ご自身の画像データに合わせて、これらの値を変更してください。
# 以前のログに基づき、320x240のRGB565形式をデフォルトにしています。

WIDTH = 160  # 画像の幅 (ピクセル)
HEIGHT = 120 # 画像の高さ (ピクセル)

# カラーモードを選択:
#  - 'RGB'    : 24-bitカラー (1ピクセルあたり3バイト)
#  - 'RGB;16' : 16-bitカラーのRGB565形式 (1ピクセルあたり2バイト)
MODE = 'RGB;16'

INPUT_FILENAME = "image_data.bin"      # 入力するバイナリファイル名
OUTPUT_FILENAME = "output.png"    # 出力するPNGファイル名
# --- ▲設定項目▲ ---


def convert_bin_to_png():
    """
    生のバイナリ画像データを読み込み、PNGファイルとして保存する関数
    """
    # 1ピクセルあたりのバイト数を決定
    bytes_per_pixel = 3 if MODE == 'RGB' else 2
    expected_size = WIDTH * HEIGHT * bytes_per_pixel

    # 入力ファイルが存在するかチェック
    if not os.path.exists(INPUT_FILENAME):
        print(f"エラー: 入力ファイル '{INPUT_FILENAME}' が見つかりません。")
        return

    # バイナリモードでファイルを開いて読み込む
    print(f"'{INPUT_FILENAME}' を読み込み中...")
    with open(INPUT_FILENAME, "rb") as f:
        raw_data = f.read()

    # 読み込んだデータサイズが正しいかチェック
    if len(raw_data) != expected_size:
        print(f"警告: データサイズが不正です。")
        print(f"  期待されたサイズ: {expected_size} バイト")
        print(f"  実際のファイルサイズ: {len(raw_data)} バイト")
        print("設定した幅、高さ、モードが正しいか確認してください。")
        # return # ここで処理を中断する場合はコメントを外す

    try:
        # 生データからPillowのImageオブジェクトを生成
        # 'raw'デコーダーを使って、指定したピクセル形式でデータを解釈させる
        print("画像を再構築中...")
        image = Image.frombytes('RGB', (WIDTH, HEIGHT), raw_data, 'raw', MODE)

        # PNGファイルとして保存
        image.save(OUTPUT_FILENAME)
        
        print("-" * 30)
        print(f"✅ 成功！ 画像を '{OUTPUT_FILENAME}' として保存しました。")
        print("-" * 30)

    except Exception as e:
        print(f"エラー: 画像の変換中に問題が発生しました: {e}")

# スクリプトとして実行された場合にのみ関数を呼び出す
if __name__ == '__main__':
    convert_bin_to_png()