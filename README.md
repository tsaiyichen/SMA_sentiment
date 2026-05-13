# 業配文情緒特徵萃取模組 (Advertorial Sentiment Extraction)

用於處理社群平台文章，將非結構化文本轉換為連續數值的「情緒分數」，作為特徵供後續分類使用。

## 使用模型
* **模型**: [`tabularisai/multilingual-sentiment-analysis`](https://huggingface.co/tabularisai/multilingual-sentiment-analysis)
* **優勢**: 多語系支援，能精準判讀台灣論壇常見的中英夾雜語境）。

## 產出特徵說明
針對長文本，採用「400 字滑動切片」處理，將文章每四百次切成一個段落，分段算出情緒，並產出以下兩個核心特徵：

1. **`expected_sentiment_value` (情緒期望值)**
   * **範圍**: `1.0` (極負向) ~ `5.0` (極正向)
   * **意義**: 綜合文章各段落機率算出的期望值分數，反映整體情緒傾向。
2. **`sentiment_volatility` (情緒波動度)**
   * **範圍**: `0.0` 起算
   * **意義**: 文章各段落情緒的標準差。接近 0 代表「從頭嗨到尾」；數值大代表「有起承轉合」。

## 後續
* 產出特徵後，使用 Pandas merge 透過 file_name 將情緒特徵 Left Join 回主資料表