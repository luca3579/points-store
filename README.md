# Points Store System

## 專案概述

基於 Python 3.11 和 FastAPI 點數兌換系統。本專案展示了一個穩健後端架構，旨在處理併發交易 (Concurrent Transactions)，確保資料一致性 (Data Consistency)，並為電子商務操作提供安全的 API。

## 技術堆疊 (Technical Stack)

*   **Web Framework**: FastAPI (Asynchronous, High-performance)
*   **Database ORM**: SQLAlchemy (AsyncIO support)
*   **Database**: SQLite (with aiosqlite for async support) / Compatible with PostgreSQL
*   **Authentication**: JWT (JSON Web Tokens) with RBAC (Role-Based Access Control)
*   **Testing**: Pytest, Pytest-Asyncio
*   **Frontend**: Vanilla JavaScript, CSS (Responsive Design)

## 系統架構 (System Architecture)

本應用程式採用 **分層架構 (Layered Architecture)** 結合 **Repository Pattern**，以確保關注點分離 (Separation of Concerns)、可維護性 (Maintainability) 和可測試性 (Testability)。

### 1. Presentation Layer (Routers)
*   處理 HTTP 請求與回應。
*   使用 Pydantic Schemas 進行輸入驗證。
*   將業務邏輯委派給 Service Layer。
*   **位置**: `app/routers/`

### 2. Service Layer (Business Logic)
*   封裝核心業務規則與交易管理 (Transaction Management)。
*   協調多個 Repositories 之間的操作。
*   確保複雜操作（如兌換流程）的原子性 (Atomicity)。
*   **位置**: `app/services/`

### 3. Data Access Layer (Repositories)
*   將資料庫操作從業務邏輯中抽象化。
*   實作 CRUD 操作與複雜查詢。
*   **位置**: `app/repositories/`

## 核心工程特性 (Key Engineering Features)

### 併發控制與資料一致性 (Concurrency Control & Data Consistency)
為了解決電子商務系統中常見的 Race Conditions（例如：庫存超賣、點數雙重花費），本專案實作了 **悲觀鎖 (Pessimistic Locking)** 機制：

*   **Atomic Transactions**: 所有關鍵操作（兌換、儲值）都封裝在資料庫交易中。
*   **Row-Level Locking**: 使用 `SELECT ... FOR UPDATE` 在處理過程中鎖定商品庫存與使用者餘額記錄。
*   **Idempotency**: 實作 Idempotency Keys 以防止同一請求被重複處理。

### 安全性實作 (Security Implementation)
*   **JWT Authentication**: 實作基於 Access Tokens 和 Refresh Tokens 的安全、無狀態 (Stateless) 認證機制。
*   **Role-Based Access Control (RBAC)**: 針對不同使用者角色（User vs. Merchant）強制執行嚴格的權限檢查。
*   **Rate Limiting**: 保護 API Endpoints 免受濫用與 DoS 攻擊。
*   **Password Hashing**: 使用 bcrypt 進行安全的密碼儲存。

## 安裝與設定 (Setup and Installation)

### 前置需求
*   Python 3.11 或更高版本
*   pip (Python Package Installer)

### 安裝步驟

1.  **Clone 專案**
    ```bash
    git clone <repository-url>
    cd points-store
    ```

2.  **建立虛擬環境**
    ```bash
    python -m venv venv
    ```

3.  **啟動虛擬環境**
    *   Windows: `.\venv\Scripts\activate`
    *   Linux/Mac: `source venv/bin/activate`

4.  **安裝依賴套件**
    ```bash
    pip install -r requirements.txt
    ```

5.  **環境變數設定**
    複製範例設定檔並進行配置：
    ```bash
    cp .env.example .env
    ```
    *注意：請務必在 `.env` 檔案中設定一個高強度的 `JWT_SECRET_KEY`。*

6.  **啟動應用程式**
    ```bash
    uvicorn app.main:app --reload
    ```

## API 文件

本應用程式提供由 OpenAPI 自動產生的互動式 API 文件。

*   **Swagger UI**: `http://localhost:8000/docs`

## 測試 (Testing)

本專案包含使用 Pytest 編寫的完整測試套件。

```bash
# 執行所有測試
pytest tests/ -v

# 執行測試並顯示覆蓋率報告
pytest tests/ -v --cov=app
```

## License

MIT License
