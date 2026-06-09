def build_stock_sections() -> list[str]:
    return [
        "結論",
        "目前股價狀態",
        "基本面觀察",
        "技術面觀察",
        "籌碼面觀察",
        "近期新聞影響",
        "風險提醒",
        "可追蹤重點",
    ]


def build_stock_follow_ups() -> list[str]:
    return [
        "幫我把技術面拆開講得更細一點",
        "這檔目前最大的風險是什麼",
        "和同類股相比它現在強在哪裡",
    ]


def build_stock_guardrails() -> list[str]:
    return [
        "只使用 structured_data 內已提供的資料，不自行補數字或假設即時行情。",
        "不可直接給出絕對買進、賣出、保證獲利等投資指令。",
        "若資料不足，必須明確指出缺少哪一塊資料，再給出保守分析。",
        "回答中必須對齊資料時間(data_time/dataTime)與資料來源(sources)。",
        "語氣可提供判讀與觀察重點，但不能偽裝成投資建議。",
    ]
