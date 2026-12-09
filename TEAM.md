# Nhóm Day 23 · Cabin Data QC

- Tên nhóm: vtv24h
- Level/lớp: L2A
- URL fork public: https://github.com/dawn2819/K5-L23-Day23-03046-VuVanDang-Cabin-Data-QC

| MSSV | Họ và tên | Phần việc | Người kiểm chéo |
| --- | --- | --- | --- |
| 2A202603046 | Vũ Văn Đằng | Setup & tích hợp `src/kiem_cabin.py`; Hồ sơ (TODO-1, TODO-2, +Danh tính nâng cao); xác nhận cờ Hồ sơ + mẫu ngoài cờ vào `ket-qua/issue_list.csv`; chạy `cham_report.py` & sinh `ket-qua/report_CAB-B01.csv`; soát fork public & nộp; báo cáo cá nhân & Ô 5 | Bùi Thảo Linh |
| 2A202603096 | Đinh Hồng Hải | DMS & Bài 3 (`src/kiem_cabin.py`: TODO-3, TODO-4, TODO-5, +MAR/kịch bản, +Vị trí Bài 3); viết quy tắc AI & bộ thử 5 sai / 5 đúng trong `ket-qua/prompt_ai.md`; dùng `src/xem.py` xác nhận mẫu cờ DMS/Bài 3 + mẫu ngoài cờ vào `ket-qua/issue_list.csv`; báo cáo cá nhân & Ô 5 | Vũ Văn Đằng |
| 2A202603093 | Bùi Thảo Linh | OMS Bài 1, 2, 4 (`src/kiem_cabin.py`: TODO-6, TODO-7, +OMS nâng cao); dùng `src/xem.py` xác nhận toàn bộ cờ OMS mức `cao` + mẫu OMS/ngoài cờ vào `ket-qua/issue_list.csv`; tổng hợp Ô 4 & quyết định lô trong `report/team/group_report.md`; báo cáo cá nhân & Ô 5 | Đinh Hồng Hải |

| Việc | Người phụ trách | Bằng chứng |
| --- | --- | --- |
| Setup và tích hợp script | Vũ Văn Đằng (chủ trì tích hợp), Đinh Hồng Hải (TODO-3–5), Bùi Thảo Linh (TODO-6–7) | `src/kiem_cabin.py` hoàn chỉnh TODO-1–7; `cham_report.py` trên `luyen/CAB-L01` đạt recall bắt buộc ≥80%, precision ≥70%; `ket-qua/report_CAB-B01.csv` |
| Đối chiếu cờ DMS, OMS và hồ sơ | Bùi Thảo Linh (toàn bộ OMS mức `cao`), Đinh Hồng Hải (DMS/Bài 3 & `prompt_ai.md`), Vũ Văn Đằng (Hồ sơ) | `ket-qua/issue_list.csv` (≥20 cờ đã xác nhận, xóa 2 dòng ví dụ), `ket-qua/issue/` (ảnh cắt nếu có), `ket-qua/prompt_ai.md` (5 sai / 5 đúng) |
| Tổng hợp Ô 4 và quyết định lô | Bùi Thảo Linh (kiểm chéo: Đinh Hồng Hải, Vũ Văn Đằng) | `report/team/group_report.md` khớp số liệu `ket-qua/report_CAB-B01.csv`, đủ cách chọn mẫu, lỗi lọt và quyết định lô dẫn mã issue |
| Soát fork và hồ sơ nộp | Vũ Văn Đằng (kiểm chéo: Bùi Thảo Linh); mỗi thành viên tự nộp trên LMS | `TEAM.md`, `report/team/<MSSV>_<HoTen>.md` (3 tệp), `git status --short` sạch trên fork public; mỗi MSSV nộp URL fork + `local/tu_cham_<MSSV>.csv` lên LMS |

## Chi tiết phần việc chung của từng thành viên (bắt buộc trước khi nộp)

1. **Báo cáo cá nhân** (đẩy lên fork): `report/team/2A202603046_VuVanDang.md`, `report/team/2A202603096_DinhHongHai.md`, `report/team/2A202603093_BuiThaoLinh.md` (theo `mau/bao_cao_ca_nhan.md`).
2. **Ô 5 tự chấm** (chỉ giữ ở `local/` và nộp riêng lên LMS, không commit lên Git): `local/tu_cham_2A202603046.csv`, `local/tu_cham_2A202603096.csv`, `local/tu_cham_2A202603093.csv` (theo `mau/tu_cham.csv`).
3. **Nộp URL fork public trên LMS**: cả 3 thành viên tự nộp URL `https://github.com/dawn2819/K5-L23-Day23-03046-VuVanDang-Cabin-Data-QC` bằng tài khoản cá nhân trước hạn lớp / trước Day 24.
