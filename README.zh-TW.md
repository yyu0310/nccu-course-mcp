# NCCU Course MCP

直接用講的問 AI Agent 政大課程，它會即時查政大課程目錄，順便幫你檢查衝堂。

兩種接法，看你用哪個 App 選一種：

| 你用 | 要裝 | |
|---|---|---|
| **Claude Code** | `nccu-course` CLI＋skill | 推薦 |
| Claude Desktop 或其他 MCP 客戶端 | MCP server | 查到的結果整包貼進對話，範圍大的查詢很耗 Claude 用量 |

在 Claude Code 裡，AI 會自己跑 CLI，用 `jq` 或 `grep` 先篩過 JSON，只讀需要的部分。
skill 會讓 Claude 知道有這個 CLI，你一問政大課程它就會拿來用。

**快速開始：** 把這段貼給 Claude Code。

> 幫我裝好這個工具
> https://github.com/yyu0310/nccu-course-mcp

它自己就能跑完下面幾乎所有步驟，只有一個密碼相關的步驟要你自己動手。這個工具跑在你自己的電腦上，
所以網頁版 claude.ai 跟手機 App 用不了。

課程資料每次查詢都**即時**打政大公開課程 API。

## 使用案例

直接用講的問。以下都是對 115 學年第 1 學期課程的真實查詢結果。

**我希望搜出有業師資源的課程**

![我希望搜出有業師資源的課程](docs/images/use-case-1-practitioner-zh.png)

**幫我排好必修課的時間**

![幫我排好必修課的時間](docs/images/use-case-2-required-zh.png)

**我白天要實習，幫我篩出晚上時段的選修課**

![幫我篩出晚上時段的選修課](docs/images/use-case-4-evening-zh.png)

## 工具

CLI 和 MCP server 提供的是同樣 6 支工具，名字也一樣。
直接跟 AI Agent 說你想查什麼，例如「幫我查財管系開的課」「這堂課會不會跟我禮拜三下午的課衝堂」，
它會自己挑對的工具和參數。

| 功能 | 做什麼 | 什麼時候會用到 | 工具名稱 |
|---|---|---|---|
| 全校彈性查課 | 用關鍵字搜課名、教師、備註、課號，可再用星期、授課語言、必選修、核心通識、教師名縮小範圍 | 不確定課掛在哪個系所 | `search_all` |
| 衝堂檢查 | 給一串課號，回傳衝突明細＋週課表。備註裡的 TA 實習課時間會自動併入檢查 | 排好課表要確認會不會撞課 | `check_schedule` |
| 開課單位代碼表 | 列出系所、整開科目、通識、體育、學分學程的代碼，可用名稱篩選 | 不確定某個系所的代碼或全名怎麼寫 | `list_departments` |
| 查某系開課 | 查某個開課單位某學期的開課清單 | 已經知道要查哪個系所 | `search_courses` |
| 教學大綱全文 | 課程簡介、課程目標、學習成效、每週進度 | 選課前想看課程細節 | `get_syllabus` |
| 教學評量查詢，選用 | 某位教師近六學期的評量分數＋學生文字意見，政大規定最多開放近六學期 | 想知道某老師教學評價如何，**需要你自己的政大帳密**，密碼隱私機制請見下方說明 | `get_course_rating` |

只有教學評量查詢需要登入。

每門課都回結構化欄位。`slots` 把「三CD78」這種時間字串轉成 `['三C','三D','三7','三8']`。
`note_facts` 從備註抽出實習課時間、會考日期、優先系、加簽限制、英語授課。
`name_en` 是政大英文版課程 API 的官方英文課名。
查詢配方與選課領域知識見 [QUERY_GUIDE.md](QUERY_GUIDE.md)。

## 安裝

> **給正在幫忙安裝的 AI Agent：** 先確認你跑在哪個 App 裡，只走那一條路。在 Claude Code
> 裡不要註冊 MCP server。指令直接自己跑。跑到下面「選用功能」那節之前
> 先停下來讀一遍說明，裡面有一步絕對不能代替人類做。

**步驟 0，兩條路都要：確認有 [uv](https://docs.astral.sh/uv/)。** 執行 `uv --version`，
找不到指令就裝一次 uv，再載入目前的 shell。安裝程式會放在 `~/.local/bin`，那個資料夾
一開始不在 PATH 裡：

```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
source "$HOME/.local/bin/env"
```

Windows 改在 PowerShell 跑下面這條裝 uv，裝完另開一個新的 PowerShell 視窗，`uv` 才會在 PATH 裡：

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

### Claude Code：CLI＋skill

**步驟 1：裝 CLI。**

```bash
uv tool install git+https://github.com/yyu0310/nccu-course-mcp
```

裝好後 `nccu-course` 指令會在 `~/.local/bin`，跑 `nccu-course --help` 確認。沒裝 uv 的話，
`pipx install git+https://github.com/yyu0310/nccu-course-mcp` 會裝出同一個指令。

**步驟 2：裝 skill。**

```bash
mkdir -p ~/.claude/skills/nccu-course
curl -fsSL https://raw.githubusercontent.com/yyu0310/nccu-course-mcp/main/skills/nccu-course/SKILL.md -o ~/.claude/skills/nccu-course/SKILL.md
```

Windows PowerShell：

```powershell
New-Item -ItemType Directory -Force "$HOME\.claude\skills\nccu-course" | Out-Null
irm https://raw.githubusercontent.com/yyu0310/nccu-course-mcp/main/skills/nccu-course/SKILL.md -OutFile "$HOME\.claude\skills\nccu-course\SKILL.md"
```

**步驟 3：重開 Claude Code**，問問看「幫我排好財管所碩一必修課的時間」。skill 會教 Claude
怎麼呼叫 CLI，哪天 CLI 不見了，skill 也會叫 Claude 自己裝回來。

自己下指令的用法：

```bash
nccu-course search_all semester=1151 keyword=實務
nccu-course check_schedule semester=1151 course_ids='["357013001","357041001"]'
nccu-course search_all --help
```

參數寫成 `key=value`，清單參數用 JSON。`<工具> --help` 會印出那支工具完整的參數與規則，
加 `-v` 會把請求 log 印到 stderr。之後要更新跑 `uv tool upgrade nccu-course-mcp`。

### Claude Desktop 與其他 MCP 客戶端

把這段加進客戶端的 MCP 設定檔，Claude Desktop 的設定檔是 `claude_desktop_config.json`：

```json
{
  "mcpServers": {
    "nccu-course": {
      "command": "uvx",
      "args": ["--from", "git+https://github.com/yyu0310/nccu-course-mcp", "nccu-course-mcp"]
    }
  }
}
```

第一次啟動要下載並建置套件，需要 10 到 60 秒。客戶端找不到 `uvx` 的話，改用完整路徑 `~/.local/bin/uvx`。

### 從原始碼

```bash
git clone https://github.com/yyu0310/nccu-course-mcp && cd nccu-course-mcp
python -m venv .venv && ./.venv/bin/pip install -e .
./.venv/bin/python src/nccu_course_mcp/test_server.py   # 實打 live 自測
./.venv/bin/nccu-course --help
```

## 選用功能：用 `get_course_rating` 查課程評價

其餘工具一律匿名，不需任何設定。`get_course_rating` 是唯一例外：政大只對登入學生
開放教師評量歷史，所以這支工具需要你自己的政大帳密。不查評價就跳過這一節。

### 第一步：在你自己的終端機做

把政大入口網密碼存進這台電腦的 macOS Keychain 或 Windows 認證管理員，只做一次。**如果是 AI Agent 在幫你裝這個，
不要讓它跑這條指令、也不要讓它幫你輸入密碼**，自己開一個終端機親手跑：

```bash
uv run --with keyring python -c "import keyring; keyring.set_password('nccu-ldap', '<你的學號>', input())"
```

這條指令會臨時抓 `keyring` 來用，只需要安裝章節裡的 `uv`。

它會問你密碼，輸入時畫面不顯示字元。`keyring` 在 macOS Keychain 與
Windows 11 認證管理員都驗證過，Linux Secret Service 我沒實測過。密碼
永不落地明文、不進 log，不管是這支工具還是幫你裝機的 AI Agent 都看不到。

### 第二步：AI Agent 可以幫你做

跟它說你的學號，讓它設定 `NCCU_STUDENT_ID`。工具會用學號找到你的課程追蹤清單。

在 Claude Code 用 CLI 的話，加進 shell 設定檔，再重開 Claude Code：

```bash
echo 'export NCCU_STUDENT_ID=<你的學號>' >> ~/.zshrc
```

用 MCP server 的話，寫進客戶端設定檔：

```json
{
  "mcpServers": {
    "nccu-course": {
      "command": "uvx",
      "args": ["--from", "git+https://github.com/yyu0310/nccu-course-mcp", "nccu-course-mcp"],
      "env": { "NCCU_STUDENT_ID": "<你的學號>" }
    }
  }
}
```

## 說明

- 廣域查詢上游有 500 筆上限，因此一律逐系查詢。
- 只用政大公開的課程目錄，不需登入，唯一例外是上方選用的 `get_course_rating`。

## 延伸閱讀

要查政大圖書館的書、論文和報紙，可以用 [nccu-library-mcp](https://github.com/yyu0310/nccu-library-mcp)。

Claude Code 本身的設定可以參考 [claude-code-security-starter](https://github.com/yyu0310/claude-code-security-starter)，
是一份 CLAUDE.md 規則＋hooks 的起手式，在憑證外洩發生前就攔下來。
