import os
import pandas as pd
import numpy as np
from pathlib import Path
from transformers import pipeline
from tqdm import tqdm


def run_sentiment_analysis(input_dir: str, output_csv: str):
    input_path = Path(input_dir)
    txt_files = list(input_path.glob("*.txt"))

    if not txt_files:
        print("找不到檔案！")
        return

    print("載入模型中...")
    # 加上 top_k=None 讓模型吐出所有 5 個分類的機率
    sentiment_analyzer = pipeline(
        "sentiment-analysis",
        model="tabularisai/multilingual-sentiment-analysis",
        device=-1,
        top_k=None
    )

    label_mapping = {
        "very negative": 1, "negative": 2, "neutral": 3, "positive": 4, "very positive": 5
    }

    results = []

    for file_path in tqdm(txt_files, desc="處理進度"):
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                text = f.read().strip()
            if not text: continue

            # --- 長文本切片 ---
            chunk_size = 400
            chunks = [text[i:i + chunk_size] for i in range(0, len(text), chunk_size)]

            chunk_expected_values = []

            for chunk in chunks:
                # 這裡的 predictions 是一個 list，裡面包含 5 個字典 (代表 5 個類別的機率)
                predictions = sentiment_analyzer(chunk)[0]

                # 計算該段落的情緒期望值: (機率1 * 1分) + (機率2 * 2分) + ...
                expected_score = 0
                for pred in predictions:
                    label = pred['label'].lower()
                    prob = pred['score']
                    expected_score += label_mapping.get(label, 3) * prob

                chunk_expected_values.append(expected_score)

            # --- 綜合特徵計算 ---
            # 1. 整篇文章的平均情緒分數
            final_sentiment_value = round(np.mean(chunk_expected_values), 4)

            # 2. 情緒波動度 (標準差): 衡量文章情緒是否一致
            # 如果文章只有一段 (len=1)，標準差會是 0
            sentiment_volatility = round(np.std(chunk_expected_values), 4) if len(chunk_expected_values) > 1 else 0.0

            results.append({
                "file_name": file_path.name,
                "text_length": len(text),
                "chunks_count": len(chunks),
                "expected_sentiment_value": final_sentiment_value,  # 更精確的數值
                "sentiment_volatility": sentiment_volatility  # 取代原本不合理的 avg_confidence
            })

        except Exception as e:
            print(f"檔案 {file_path.name} 失敗: {e}")

    df = pd.DataFrame(results)
    df.to_csv(output_csv, index=False, encoding='utf-8-sig')
    print(f"\n分析完成！結果已儲存至：{output_csv}")


if __name__ == "__main__":
    CLEANED_FOLDER = r"C:\Users\eason\Desktop\NTU\SMA\after_cleaning"
    OUTPUT_CSV = r"C:\Users\eason\Desktop\NTU\SMA\sentiment_results_upgraded.csv"
    run_sentiment_analysis(CLEANED_FOLDER, OUTPUT_CSV)