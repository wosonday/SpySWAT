# Cài đặt đội agent trên Windows và WSL (SpySWAT)

Bổ sung cho [`AGENTS-TUTORIAL.md`](../AGENTS-TUTORIAL.md) (v4.2), [`AGM-TEAM.md`](AGM-TEAM.md) và
[`HERDR-CORE-BOT.md`](../HERDR-CORE-BOT.md). Các tệp đó nói **ai làm gì**; tệp này nói **mở các agent
thế nào và theo dõi cuộc trò chuyện ở đâu** trên dự án SpySWAT. Phiên bản và lệnh trong tệp được đối chiếu
với `--version` và `--help` trên máy Windows 11 ngày 2026-12-24.

| Công cụ | Bản | Vai trong đội (v4.2) |
|---|---|---|
| Claude Code (`claude`) | 2.1.357 | Điều phối / Kiến trúc sư (Opus, Ponytail `off`/`lite`); chỉ duyệt khi `agy` và Codex không giải được |
| Codex CLI (`codex`) | 0.178.0 | `win`: tích hợp, kiểm Windows, giữ `BRANCHES.md` (`codex-mgr`). `wsl`: viết code bậc `vừa`/`mạnh` và chạy test Linux |
| Antigravity CLI (`agy`) | 1.6.3 | Viết code bậc `vừa`/`mạnh` (effort `medium`), **Reviewer mặc định** (`gemini-4-hydrogen-high` → `gemini-4-neon-high`), docs (`gemini-4-hydrogen-low`/`-medium`); điều phối khi người dùng chọn |
| OpenCode (`opencode`) | 2.5.1 | Chỉ bản miễn phí `opencode/deepseek-v4.1-flash-free`: `explore` (chỉ đọc) và `worker-fast` (1–2 tệp lá đã có test) |
| `agm` (`agmag`) | 0.12.0 | Điều phối trên `herdr-core`: `agm daemon`, `agm tui`, `agm spawn`, `agm send`, `agm inbox`, `agm quota`, `agm branch`, `agm mcp`, `agm skills` |
| herdr-core (`hc`) | 0.1.23 | Nền chạy terminal và sự kiện cho `agm` |
| herdr TUI (`herdr`) | 0.9.5 | Màn hình chung: mở, xem trạng thái, can thiệp |
| `gemini-api` CLI | 0.5.0 | Pool riêng (`GEMINI_API_KEY`) để tóm tắt PDF, ảnh, log dài; chỉ tham khảo, không thay Review/Audit |
| GitHub Copilot CLI (`copilot`) | 1.0.128 | Chỉ dùng khi bật chế độ nhiều lane (`copilot-git`, xem [`COPILOT-GIT.md`](COPILOT-GIT.md)) |

Dữ liệu lưu vực thật chỉ xử lý bằng model cục bộ, hoặc khi người dùng đồng ý gửi lên cloud. SWAT chạy trên
Windows, nên kết quả test trong WSL không thay cho lần chạy trên Windows.

---

## 1. Cài một lần

Chạy trong PowerShell, từ thư mục gốc của repo.

### 1.1. Gắn tích hợp herdr cho từng agent

```powershell
herdr                                       # lần đầu: onboarding, tạo session "default"
# trong herdr, mở một pane rồi chạy:
herdr integration install claude            # khôi phục phiên Claude khi herdr khởi động lại
herdr integration install codex             # báo trạng thái working/blocked/done của Codex
herdr integration install opencode          # plugin trạng thái cho OpenCode
herdr integration install antigravity-cli   # trạng thái cho agy
herdr integration status                    # kiểm: 4 dòng trên phải là "current"
```

Tích hợp ghi hook/plugin vào thư mục cấu hình của từng agent trong hồ sơ người dùng, nên mỗi người tự chạy
trên máy mình.

### 1.2. Chuẩn bị `agm`

```powershell
agm hook install                            # thêm statusline báo % ngữ cảnh và hạn mức; không ghi đè cấu hình có sẵn
agm daemon --bg                             # theo dõi sự kiện, đo token, xoay phiên
agm daemon status --json
agm sys --check --json
agm quota --account win --refresh --json
agm quota --account wsl --refresh --json
```

Chỉ daemon trên Windows quản lý cơ sở dữ liệu chung. Cấu hình tài khoản `win`/`wsl` và cách nâng cấp:
[`AGM-0.4.0-GUIDE.md`](AGM-0.4.0-GUIDE.md#15-agm-0120). `agm send` thay cho herdr-mesh ở bản hướng dẫn trước.

### 1.3. Agent của OpenCode

Repo khai báo quyền theo vai trong `.opencode/agents/`. Theo v4.2 chỉ **`explore`** và **`worker-fast`** được
giao việc qua OpenCode, đều ghim `opencode/deepseek-v4.1-flash-free`. `worker-mid`, `worker-strong` và
`reviewer` giữ lại bảng quyền để tham khảo; việc của ba vai này chạy bằng `agy` hoặc Codex.

```powershell
opencode models | Select-String 'opencode/deepseek-v4.1-flash-free'   # phải thấy đúng ID có đuôi -free
```

Không bỏ đuôi `-free`, không chạy `openai/*` qua OpenCode và luôn tắt Extra Usage. Khi gặp `429`, dừng và
chuyển việc sang `agy` effort `medium` hoặc Codex. Chi tiết:
[`OPENCODE-WORKERS-REVIEWER.md`](OPENCODE-WORKERS-REVIEWER.md).

### 1.4. WSL `Ubuntu-D`

`scripts/wsl_agent.sh` chạy Codex và `agy` trong WSL. Gọi từ PowerShell bằng `--exec`; `wsl --` làm mất dấu
`\` trong đường dẫn Windows.

```powershell
wsl -d Ubuntu-D --exec bash -lc "command -v agm.exe codex agy"         # phải in ra ba đường dẫn
```

`.gitattributes` giữ LF cho `*.sh`. Nếu script báo `\r: command not found`, tệp đã bị đổi sang CRLF.

---

## 2. Mở đội mỗi ngày

### 2.1. Bố cục trong herdr

```powershell
herdr                                       # gắn lại session cũ nếu đã có
```

Phím: `Ctrl+b` thả ra rồi bấm phím lệnh. `v` chia phải, `-` chia dưới, `c` tab mới, `q` rời (agent vẫn chạy),
`?` xem mọi phím. Chuột dùng được: bấm pane, kéo viền, chuột phải.

| Workspace / tab | Pane | Lệnh | Tên agent |
|---|---|---|---|
| SpySWAT / `lead` | trái | `claude` với Opus (hoặc `agy --model claude-opus-5-5-high --mode plan --sandbox`) | `arch` |
| SpySWAT / `lead` | phải | `codex` | `codex-mgr` |
| SpySWAT / `ops` | một pane | `agm tui` (hạn mức, % ngữ cảnh, hộp thư) | — |
| SpySWAT / `review` | một pane | `agy --model gemini-4-hydrogen-high --mode plan --sandbox` | `review` |
| Mỗi đầu việc | một workspace riêng trong `.wt/<ID>` | xem mục 2.2 | `w-<id>-<n>` |

Bật xoay phiên có quản lý một lần cho mỗi phiên mở tay:

```powershell
agm manage arch
agm manage codex-mgr
```

### 2.2. Mở thợ cho một đầu việc (mỗi việc một worktree)

```powershell
# 1. Điều phối viết brief theo .agents/templates/task.md, rồi kiểm định dạng:
python -B templates/check_brief.py .agents/tasks/cal-1.md
# 2. Tạo worktree + workspace riêng:
herdr worktree create --cwd . --branch feat/cal-1 --path .wt/cal-1 --label cal-1 --focus
```

Trong pane của workspace mới, chọn đúng bậc ghi ở `tier:`:

```powershell
# Bậc nhanh: OpenCode Free. Nối $null vì opencode run có thể treo khi chờ stdin.
$null | opencode run --agent worker-fast --model opencode/deepseek-v4.1-flash-free "Read .agents/tasks/cal-1.md. Use only skill_refs, change only files_allowed, and report skills_applied and exact results."

# Bậc vừa / mạnh: agy effort medium (chỉ sửa tệp; người điều phối chạy test và commit)
agy --model gemini-4-hydrogen-medium --mode accept-edits --sandbox -p="Read .agents/tasks/cal-1.md. Follow only skill_refs and edit only files_allowed."
```

Bậc `mạnh` ưu tiên Codex; lệnh Codex WSL (`codex-impl`) nằm ở [`AGM-TEAM.md`](AGM-TEAM.md#chạy-song-song).
`.wt/` đã có trong `.gitignore`. Sau khi merge: `herdr worktree remove`, rồi `git branch -d feat/cal-1`.

### 2.3. Kiểm và duyệt

Thứ tự cổng nằm ở `AGENTS.md` → "Gate order". Với `agy` không giao diện, đưa brief, nhật ký, `git diff` và
tệp nguồn liên quan vào một thư mục có `REVIEW-INPUT.md`: ở chế độ `--mode plan --sandbox`, `agy` từ chối mọi
lệnh shell và vẫn trả mã thoát 0 với nội dung rỗng. Luôn kiểm kích thước đầu ra.

---

## 3. Theo dõi các cuộc trò chuyện

Ba tầng, từ nhanh đến bền:

### 3.1. Đang diễn ra: herdr và `agm`

- **Thanh bên của herdr:** trạng thái từng agent (`working` / `blocked` / `done` / `idle`) gộp theo
  workspace. `blocked` = agent đang chờ bạn trả lời.
- **Đọc mà không cần chuyển pane:**

```powershell
herdr agent list
herdr agent read codex-mgr --lines 80                    # 80 dòng gần nhất
herdr agent wait w-cal-1-1 --until done --until blocked  # chờ thay vì ngồi xem
agm inbox                                                # câu hỏi, cảnh báo, agent bị chặn
agm send codex-mgr --type REPORT --task cal-1 "Xong bước 2; xem .agents/log/cal-1.md"
```

`agm send` từ chối khi agent đích đang `working`. Khi đó không gửi lại liên tục: người điều phối đọc
`.agents/log/<ID>.md`.

### 3.2. Bền vững: tệp `.agents/` + git

Tin nhắn chỉ là con trỏ; nội dung nằm trong tệp đã commit:

```powershell
git log --oneline -- .agents/                       # mọi brief, nhật ký, duyệt, báo cáo
git log --oneline main..feat/cal-1                  # một nhánh làm gì
Get-Content .agents/log/cal-1.md                    # nhật ký của thợ
Get-ChildItem .agents/reviews/cal-1-*.md            # các vòng duyệt
```

### 3.3. Lịch sử đầy đủ của từng công cụ

| Công cụ | Mở lại phiên | Danh sách / xuất | Nơi lưu |
|---|---|---|---|
| Claude Code | `claude -c` (phiên gần nhất), `claude --resume` (chọn) | trong `--resume` | `~\.claude\projects\<project-folder-slug>\*.jsonl` |
| Codex | `codex resume --last`, `codex resume <id>` | `codex resume` (bộ chọn) | `~\.codex\sessions\` |
| OpenCode | `opencode -c`, `opencode -s <id>` | `opencode session list`, `opencode session export <id>` | dịch vụ nền của OpenCode |
| `agy` | `agy --conversation <id>` | `agm log <id>` | hồ sơ người dùng (Windows và WSL riêng) |

Các tệp lịch sử này nằm ngoài repo và có thể chứa dữ liệu riêng: không commit chúng (repo công khai). Điều gì
cần giữ lâu thì ghi vào `.agents/`.

### 3.4. Từ xa (điện thoại / máy khác)

herdr giữ mọi pane khi bạn rời. Từ máy khác: `herdr --remote <máy-ssh>`; từ điện thoại: SSH vào máy này rồi
chạy `herdr`. Windows cần bật **OpenSSH Server** (Settings → System → Optional features) trước.

---

## 4. Gỡ rối nhanh

| Triệu chứng | Cách kiểm |
|---|---|
| Agent không hiện hoặc sai trạng thái | `herdr agent list`, `herdr agent explain <mã> --json` |
| Lệnh `herdr agent ...` báo không kết nối | Chưa mở `herdr` (server chưa chạy); `herdr status` |
| `agm` không thấy terminal hoặc không xoay phiên | `agm daemon status --json`, `agm ps`, `agm policy --help` |
| `agy -p` không in gì | Chế độ `plan` đã từ chối lệnh shell; đưa `REVIEW-INPUT.md` như mục 2.3 |
| `opencode run` treo | Thêm `$null \|` phía trước và `--standalone` |
| Dừng hết | `herdr server stop` (agent dừng theo) |
| Nhật ký herdr | `%APPDATA%\herdr\` |

Các lỗi đã gặp trên Windows và cách xử lý: [`WINDOWS-AGENT-RUNTIME.md`](WINDOWS-AGENT-RUNTIME.md).
