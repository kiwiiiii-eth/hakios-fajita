# iOS 26 在 OnePlus 6T（除錯版，暫緩）

[English](ios26.md)

> [!NOTE]
> **2026-12-20 起暫緩**：iOS 26 線未來不太會維護，暫停更新。下面是停下時的狀態。
> 想日常使用請用 iOS 16.5 的版本：[最新 release](https://github.com/kiwiiiii-eth/hakios-fajita/releases/latest)。

> [!WARNING]
> **這是開發中的除錯版，不是給一般人用的 Beta。** 沒有安裝包、沒有 `setup.sh`；只能從 Mac 以 RAM 開機測試。
> 想日常使用請用 [iOS 16.5 的 Beta 0.8.1](../releases/v0.8.1-beta.md)。

iOS **26.5.2**（23F84，iPhone 11 的 IPSW）跑在同一套開源 XNU 上：核心換成 xnu-12377.121.6，6T 全部驅動搬過去。
原始碼在 [hakios-xnu-kernel 的 `ios26` 分支](https://github.com/kiwiiiii-eth/hakios-xnu-kernel/tree/ios26)。

## 現況（2026-11-28）

✅ 可用 · 🟡 部分 · ❌ 還沒

| | 功能 | | 說明 |
|---|---|:---:|---|
| **系統** | 開機、鎖定畫面、主畫面、設定 | ✅ | 從 Mac 以 RAM 開機；系統映像放在 `userdata` |
| | 開機時間 | 🟡 | 到鎖定畫面約 2～3 分鐘（每次都重建 App 資料庫） |
| | 資料保留 | ❌ | `/private/var` 每次開機都是空的 |
| | 鑰匙圈 | ✅ | 可讀寫 |
| **畫面** | 觸控、按鍵 | ✅ | |
| | GPU | 🟡 | iOS 26 只走 Metal；這裡換成 OpenGL ES（Mesa，Adreno 630） |
| | 閃爍、文字白光、綠色橫紋 | ✅ | 已修 |
| | 流暢度 | 🟡 | 明顯卡頓 |
| | 部分彈出視窗 | 🟡 | Wi‑Fi 密碼視窗畫不完整 |
| | 設定的圖示 | 🟡 | Wi‑Fi、藍牙、熱點、電池、相機那幾列沒有圖示 |
| **連線** | Wi‑Fi 掃描 | ✅ | |
| | Wi‑Fi 開放網路 | ✅ | 可連上、拿到 IP（20 MHz） |
| | Wi‑Fi WPA2（有密碼） | ❌ | 顯示「密碼錯誤」：iOS 26 在送出連線要求前就放棄，查原因中 |
| | 藍牙 | 🟡 | `bluetoothd` 會啟動，還沒驗證配對 |
| | 行動網路 | ❌ | 還沒開始 |
| **其他** | 聲音 | ❌ | 驅動在，還沒測 |
| | 相機 | ❌ | 還沒開始 |
| | Apple 服務 | ❌ | 需要啟用的裝置；不是目標 |

## 跟 16.5 最大的差別

| | iOS 16.5 | iOS 26 |
|---|---|---|
| 畫面合成 | QuartzCore 自己支援 OpenGL ES | 只剩 Metal；我們把繪圖器換回它還留著的 OpenGL ES 那套 |
| 系統程式 | 照原樣執行 | arm64e 指令要先改寫（自寫 `pac_lower`），系統 cache 約 2,900 萬條 |
| Wi‑Fi 介面 | IO80211 舊格式 | 掃描、連線、事件結構都變大，逐一對過 |

## 下一步

1. Wi‑Fi 有密碼的網路：找出 iOS 26 放棄連線前被拒絕的那個查詢
2. 密碼視窗畫不完整、卡頓
3. 藍牙配對、聲音
4. 行動網路（CommCenter）、相機
