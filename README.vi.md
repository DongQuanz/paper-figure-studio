# Paper Figure Studio

[English (README.md)](README.md)

Skill cho coding agent kèm công cụ CLI Python 3.10+ (không cần thư viện ngoài) để thiết kế, vẽ, kiểm lỗi và xuất hình vẽ khoa học chuẩn công bố (kiến trúc mô hình, cơ chế, quy trình, graphical abstract, và hình ghép sơ đồ + biểu đồ định lượng).

Hoạt động đồng nhất trên **Antigravity**, **Claude Code** và **Codex** ở cả **Windows**, **macOS** và **Linux**.

## Tính năng chính

- **Quy trình bám sát bản thảo (`SKILL.md`):** mọi nút, mũi tên, đơn vị và số liệu đều truy vết về phương pháp, mã nguồn hoặc bảng kết quả; không bịa chi tiết.
- **Hướng dẫn thiết kế sơ đồ & bảng tra XML draw.io (`references/diagrams.md`):** bố cục theo quan hệ khoa học, các bảng màu (mềm, trầm, Okabe-Ito), công thức TikZ, và bộ style XML `.drawio` chuẩn (`html=0;whiteSpace=nowrap` để tránh lỗi `<foreignObject>` khi xuất SVG).
- **Chuẩn hình dữ liệu & hình ghép (`references/data-figures.md`):** bảng độ rộng cột của các tạp chí/hội nghị phổ biến (Nature/Science, IEEE, NeurIPS/ICML, Bioinformatics, Elsevier/Springer) và mẫu `rcParams` Matplotlib đồng bộ (`pdf.fonttype = 42` tránh lỗi Type 3 font).
- **Công cụ kiểm tra & xuất đa nền tảng (`scripts/drawio_figure.py`):**
  - Kiểm tra cấu trúc `.drawio` nén/không nén, vòng lặp `parent`, geometry và đầu nối cạnh.
  - Tự tính **cỡ chữ thực tế (pt)** và **độ dày nét thực tế (pt)** tại độ rộng đặt hình trong bài báo (`--width-mm 85` hoặc `--width-mm 175`).
  - Cảnh báo chữ tràn khung, nhãn `html=1` gây `<foreignObject>`, và self-loop thiếu waypoint (`--strict` để báo lỗi cứng).
  - Xuất **PDF** (tự crop + báo kích thước `/MediaBox`), **SVG** (kiểm tra `viewBox` & `<foreignObject>`), **PNG** độ phân giải cao (tùy chọn `--grayscale` để kiểm tra bản in trắng đen), hỗ trợ chọn trang `--page-index` và tự bọc `xvfb-run` trên Linux không có màn hình.

- **Kiểm dàn trang (`scripts/page_flow.py`, cần Poppler):** so hai bản PDF của bài báo và liệt kê các trang bị dàn lại sau khi thay hình.

## Cài đặt trên máy mới

Clone thẳng vào thư mục global skills của agent bạn dùng:

```bash
# Antigravity
git clone https://github.com/DongQuanz/paper-figure-studio.git ~/.gemini/config/skills/paper-figure-studio

# Claude Code
git clone https://github.com/DongQuanz/paper-figure-studio.git ~/.claude/skills/paper-figure-studio

# Codex
git clone https://github.com/DongQuanz/paper-figure-studio.git ~/.codex/skills/paper-figure-studio
```

Trên Windows PowerShell, thay `~` bằng `$env:USERPROFILE`.

## Dùng nhanh CLI

```bash
# Kiểm tra cấu trúc và cỡ chữ thực tế ở độ rộng 2 cột (175 mm)
python scripts/drawio_figure.py check examples/minimal_architecture.drawio --width-mm 175 --strict

# Xuất PDF, SVG, PNG (+ bản xem trước trắng đen nếu có Pillow)
python scripts/drawio_figure.py export examples/minimal_architecture.drawio \
  --width-mm 175 \
  --formats pdf svg png \
  --grayscale \
  --output-dir out \
  --force

# Sau khi thay hình: trang nào bị dàn lại?
python scripts/page_flow.py before.pdf after.pdf

# Chạy bộ unit test
python -m unittest discover -s tests -v
```

## Giấy phép

Phát hành theo giấy phép [MIT](LICENSE).
