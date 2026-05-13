import os
import re
from pathlib import Path


def clean_sponsored_text(text: str) -> str:

    # 1. 移除網址 (HTTP/HTTPS)
    text = re.sub(r'https?://\S+|www\.\S+', '', text)

    # 2. 移除 HTML 標籤 (若爬蟲未清乾淨)
    text = re.sub(r'<.*?>', '', text)

    # 3. 移除 Email
    text = re.sub(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}', '', text)

    # 4. 清理多餘的標點符號與特殊字元 (保留中英文、數字與常見基本標點)
    # 注意：這裡保留了常見的全形標點，幫助模型理解斷句
    text = re.sub(r'[^\w\s\u4e00-\u9fa5，。！？；：「」『』（）、~-]', '', text)

    # 5. 壓縮多餘的空白與換行符號
    # 將連續的換行或空白替換為單一空格，確保文本緊湊
    text = re.sub(r'\s+', ' ', text)

    return text.strip()


def process_directory(input_dir: str, output_dir: str):
    """
    批次處理資料夾內的所有 .txt 檔案
    """
    # 確保輸出資料夾存在
    Path(output_dir).mkdir(parents=True, exist_ok=True)

    input_path = Path(input_dir)
    txt_files = list(input_path.glob("*.txt"))

    if not txt_files:
        print(f"在 {input_dir} 中找不到任何 .txt 檔案。")
        return

    print(f"找到 {len(txt_files)} 個檔案，開始處理...")

    processed_count = 0
    for file_path in txt_files:
        try:
            # 讀取原始檔案 (預設使用 utf-8，若爬蟲編碼不同請在此修改)
            with open(file_path, 'r', encoding='utf-8') as f:
                raw_text = f.read()

            # 執行清洗
            cleaned_text = clean_sponsored_text(raw_text)

            # 若清洗後文章為空，則跳過 (可能整篇都是網址或雜訊)
            if not cleaned_text:
                continue

            # 寫入新的資料夾
            output_file_path = Path(output_dir) / file_path.name
            with open(output_file_path, 'w', encoding='utf-8') as f:
                f.write(cleaned_text)

            processed_count += 1

        except Exception as e:
            print(f"處理檔案 {file_path.name} 時發生錯誤: {e}")

    print(f"處理完成！共成功清洗並儲存了 {processed_count} 個檔案至 {output_dir} 資料夾。")


# --- 執行區塊 ---
if __name__ == "__main__":
    # 請將這裡替換成你實際的資料夾路徑
    INPUT_FOLDER = r"C:\Users\eason\Desktop\NTU\Advertorial_Detector\非匿名版\posts"  # 原始資料夾
    OUTPUT_FOLDER = r"C:\Users\eason\Desktop\NTU\SMA\after_cleaning"  # 清洗後輸出的資料夾

    # 執行批次處理
    process_directory(INPUT_FOLDER, OUTPUT_FOLDER)
