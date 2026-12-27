# Python Class — Vật lý với Pygame-CE và Pymunk

Kho mã dành cho lớp Python cho trẻ em: mã khởi đầu để làm bài trên lớp và các
tệp hỗ trợ lập trình bằng Sublime Text.

## Chọn bài học

- Nhánh **`physics`** (nhánh này) chứa phần 3 của khóa học: các trò chơi vật lý
  dùng **pygame-ce** và **pymunk**.
- Nhánh **`one_piece`** chứa dự án game One Piece của phần 2.
- Các phiên bản starter theo tuần được đánh dấu bằng tag. Xem trang
  **[Releases](https://github.com/trongthanh/python_class/releases)** để tải
  tệp ZIP của đúng tuần học. Tag của phần 3 bắt đầu bằng `physics-`.

## Cài Pymunk (một lần)

Pymunk là "bộ máy vật lý": nó tính trọng lực, va chạm, nảy và ma sát cho
chúng ta. Cài vào **cùng Python** mà Sublime Text dùng để chạy game:

| macOS (Terminal) | Windows (cmd) |
|---|---|
| `python3 -m pip install pymunk` | `py -3 -m pip install pymunk` |

Kiểm tra: lệnh sau phải in ra số bắt đầu bằng **7** (ví dụ `7.4.0`).

| macOS | Windows |
|---|---|
| `python3 -c "import pymunk; print(pymunk.version)"` | `py -3 -c "import pymunk; print(pymunk.version)"` |

Nếu macOS báo `externally-managed-environment` (Python cài bằng Homebrew), dùng
`python3 -m pip install --user --break-system-packages pymunk`.

Nếu chưa có pygame-ce, cài giống vậy: `python3 -m pip install pygame-ce`
(Windows: `py -3 -m pip install pygame-ce`).

## Chạy game

Giải nén bài học vào một thư mục riêng. Mở `machine.py` trong Sublime Text và
nhấn **⌘B** (macOS) / **Ctrl+B** (Windows) với build system **Python Main**
(xem bên dưới), hoặc mở terminal tại thư mục đó và chạy `python3 main.py`
(Windows: `py -3 main.py`).

**Chỉ cần chạy một lần.** Giữ cửa sổ game mở; mỗi khi em lưu `machine.py`
(**⌘S** / **Ctrl+S**), game tự dựng lại và chạy từ đầu. Nếu có dòng chữ đỏ ở
cuối cửa sổ, xem số dòng bị lỗi, sửa rồi lưu lại.

## Starter tuần 2 — Cỗ máy bi (The Marble Machine)

Starter mở ra một lưới tọa độ với dòng chữ *"Step 1: Build the world in
machine.py."* Nhiệm vụ: chỉ dùng các tấm dốc để đưa viên bi đỏ tới đích màu
xanh lá. Trên lớp, chúng ta lần lượt làm 7 bước trong `machine.py`:

1. Dựng thế giới: các thanh ray xanh dương và đích của từng màn.
2. Tạo viên bi đỏ, lơ lửng trong không gian.
3. Bật trọng lực.
4. Màn 1 — Missing Bridge: tấm dốc bằng gỗ.
5. Màn 2 — Zigzag: tấm dốc bằng băng, trơn trượt.
6. Thêm tấm dốc thứ hai để hoàn thành Zigzag.
7. Màn 3 — Rubber Jump: tấm dốc cao su giúp bi nảy lên, vượt qua bức tường.

**Điều khiển:** 1–3 chọn màn · R chơi lại · Space tạm dừng · → đi từng bước khi
đang dừng · S chạy chậm · G bật/tắt lưới · Esc thoát. Rê chuột để đọc tọa độ.

## Các tệp trong dự án

| Tệp / thư mục | Nội dung |
|---|---|
| `main.py` | Điểm khởi chạy: vòng lặp game, bàn phím, lưới và vết đi của viên bi |
| `machine.py` | **Tệp học sinh sửa:** thế giới vật lý, viên bi và các tấm dốc |
| `playground.py` | Tự nạp lại `machine.py` mỗi khi lưu và báo lỗi |
| `support/` | Công cụ hỗ trợ trình soạn thảo, không phải mã chạy game |

## Thư mục `support/`

### `Python Main.sublime-build`

**Mục đích:** nhấn Build khi đang sửa một module như `machine.py`
mà vẫn chạy `main.py` — không cần chuyển sang tab `main.py`.

#### Cài một lần trong Sublime Text

1. Chọn **Preferences → Browse Packages…** để mở thư mục Packages của Sublime.
2. Mở thư mục **`User`** trong đó.
3. Chép tệp **[`support/Python Main.sublime-build`](support/Python%20Main.sublime-build)**
   vào thư mục `User`. Không chép cả thư mục `support` vào `User`.
4. Quay lại Sublime, chọn **Tools → Build System → Python Main**.
5. Mở một tệp Python trong bài học, lưu các module vừa sửa, rồi nhấn:
   - **macOS:** `⌘B`
   - **Windows / Linux:** `Ctrl+B`

Ví dụ, khi đang sửa `machine.py`:

```text
thu_muc_bai_hoc/
  main.py        ← tệp được chạy
  machine.py     ← tab đang mở
  playground.py
```

Build system đặt thư mục làm việc là thư mục của tệp đang mở và chạy
`main.py` **trong cùng thư mục đó**. Vì vậy, nó cũng chọn đúng bài khi máy có
nhiều thư mục bài học. Nó **không tìm ngược lên thư mục cha**: nếu đang mở
module trong một thư mục con không có `main.py`, hãy Build từ một module nằm
cạnh `main.py`.

#### Chọn đúng Python

- macOS / Linux: mặc định dùng `python3`.
- Windows: mặc định dùng `py -3`.
- Python được chọn phải có pygame-ce và pymunk. Nếu gặp lỗi
  `No module named pygame` hoặc `No module named pymunk`, hãy cài vào đúng
  Python đó hoặc sửa `cmd` trong bản build system đã chép vào `Packages/User`
  để trỏ đến Python đang dùng trong lớp.
- Nếu dùng môi trường ảo, thay lệnh bằng đường dẫn đến Python của môi trường
  đó. Không dùng Python tích hợp bên trong Sublime để chạy game.

Ví dụ dùng Python của môi trường ảo trên macOS / Linux:

```json
"cmd": ["/duong/dan/den/.venv/bin/python", "-u", "$file_path/main.py"]
```

Trên Windows, sửa `cmd` bên trong mục `windows`; đường dẫn JSON cần dùng
`\\` thay cho `\`:

```json
"windows": {
    "cmd": ["C:\\duong\\dan\\.venv\\Scripts\\python.exe", "-u", "$file_path/main.py"]
}
```

Nếu Sublime không tìm thấy `python3` hoặc `py`, dùng đường dẫn đầy đủ đến
Python. Đóng cửa sổ game trước khi Build lại.

Tham khảo: [Sublime Text — Build Systems](https://www.sublimetext.com/docs/build_systems.html).
