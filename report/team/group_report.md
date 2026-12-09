# Hồ sơ gói dữ liệu cabin GĐ2 — Ô 4: QC tự động (lô CAB-B01)

Người lập: Bùi Thảo Linh (2A202603093)   Ngày: 2026-12-09   Guideline: Day21-DMS Gán nhãn và kiểm tra · Day22-OMS và kiểm tra

## 1. Máy quét gì
| Phần | Số mục quét | Số cờ | Cờ mức cao |
|---|---|---|---|
| Hồ sơ (manifest, phiếu, chia tập, ma trận) | 354 dòng manifest · 56 phiếu · 354 dòng chia tập · 15 ô ma trận | 29 | 26 |
| DMS (frame, sự kiện, Bài 3) | 8 clip / 2880 frame · 11 sự kiện *(trên `main` mới chạy checker sự kiện cơ bản; TODO-3–5 & DMS nâng cao ở nhánh `feat/dms-hai` chờ tích hợp)* | 2 | 2 |
| OMS (Bài 1, 2, 4) | 40 ảnh / 264 nhãn COCO · 1632 dòng pose | 20 | 10 |

Tổng số cờ trong `ket-qua/report_CAB-B01.csv` trên nhánh hiện tại: **51 cờ** (**38 cờ mức `cao`**, 8 `tb`, 5 `thap`).

## 2. Người xem gì
- Đã mở ảnh/đối chiếu bảng: **51/51 cờ** trên `main` (gồm toàn bộ **10/10 cờ OMS mức `cao`**, 10/10 cờ OMS nâng cao `tb`/`thap` bằng `src/xem.py`, toàn bộ 29/29 cờ Hồ sơ đối chiếu trực tiếp trên `manifest.csv`, `phieu_dong_y.csv`, `chia_tap.csv`, `nguoi_tham_gia.csv`, và 2/2 cờ DMS cơ bản). Tổng cộng ghi nhận **43 dòng** trong `ket-qua/issue_list.csv` (`I-001`–`I-021` phần Hồ sơ; `I-041`–`I-062` phần OMS; mã `I-022`–`I-040` dành cho phần DMS của Đinh Hồng Hải trên `feat/dms-hai`).
- Trong số đã mở (51 cờ của `report_CAB-B01.csv`): **47 cờ trỏ tới lỗi thật**, **4 cờ hợp lệ** (`ghe_tre_khong_tre` mức thấp ở các ghế trẻ em thực sự trống: `I-055`–`I-058`) → **precision ước lượng = 92,2%** (riêng phần bắt buộc mức `cao`: **38/38 = 100%**; riêng OMS toàn phần: **16/20 = 80%**, OMS mức `cao`: **10/10 = 100%**).
- Mẫu kiểm tay ngoài cờ (ảnh/dòng KHÔNG bị cờ): **7 nhóm mẫu** (`I-019`–`I-021` gồm bẫy `GPS tắt khi thu`, đại diện 54 dòng `synth` không phiếu, 10 dòng `real` sạch; `I-059`–`I-062` gồm khoanh tay ảnh 24, `UNCERTAIN_SCOPE` ảnh 29, người lớn bế trẻ ảnh 7 và 5 ảnh OMS sạch `1, 2, 16, 25, 34`), phát hiện **0 lỗi bỏ lọt trực tiếp** (riêng `cab_2053.mp4` ở `I-021` có lệch phụ kiện kịch bản so với `nguoi_tham_gia.csv`) → **ước lượng lỗi lọt phần Hồ sơ & OMS ≈ 0%** trên mẫu kiểm. *(Lưu ý: phần DMS TODO-3–5 chưa tích hợp vào `main` nên các lỗi DMS mức frame/EAR/Bài 3 đang do nhánh `feat/dms-hai` xử lý.)*

## 3. Rủi ro đã biết (nói thật phần còn lọt)
- Loại lỗi script không thấy được:
  - **OMS:** sai lệch kích thước hộp `person`/`child_seat`/`item` lỏng hoặc khít (box drift), gán sót hoàn toàn nhãn `person`/`item` ngoài `child_seat`, nhầm `age` (adult/child) ở ghế sau (S2–S5) hoặc mặt nạ `seatbelt` `lap` thiếu/lệch nhẹ chưa chạm ngưỡng trùng >30%.
  - **Hồ sơ:** ma trận phủ đếm theo `phu_kien` mặc định trong `nguoi_tham_gia.csv` chứ chưa kiểm độ khớp với phụ kiện thực tế của kịch bản từng clip (ví dụ `cab_2053.mp4` là `DMS-07` đeo khẩu trang nhưng `P047` ghi `phu_kien=khong`, `I-021`).
  - **DMS:** trên nhánh `main` trước khi gộp `feat/dms-hai`, các lỗi `su_kien_vs_frame`, `ear_vs_nhan`, `dao_trai_phai`, `trung_point_id`, `occ_va_out`, `mar_vs_nhan` chưa nằm trong `report_CAB-B01.csv` của `main`.
- Quy tắc còn báo nhầm nhiều:
  - `ghe_tre_khong_tre` (mức `thap`): sinh 5 cờ trong đó **4/5 là ghế trẻ em trống hợp lệ** (`I-055`–`I-058`), chỉ 1/5 là bỏ sót nhãn trẻ thật (`I-054`, ảnh 36). Tuy nhiên quy tắc này vẫn cần giữ ở mức `thap` vì không thể phân biệt ghế trống và thiếu nhãn trẻ nếu không mở ảnh.
  - `seat_theo_hong` có thể trùng đối tượng với `trung_ghe` (ảnh 3, `I-041`) khi người ngồi sai ghế làm trùng nhãn ghế khác; giữ nguyên cả hai cờ giúp người kiểm tìm ra nguyên nhân gốc nhanh hơn.

## 4. Quyết định lô: Rework
- Quyết định: **Rework** (không Release; giữ dữ liệu để sửa nhãn/hồ sơ và thu bổ sung trước khi giao khách hoặc đưa vào train/test).
- Lý do (dẫn mã issue):
  1. **Vi phạm pháp lý & đồng ý (`I-001`–`I-006`):** `P021` đã rút đồng ý (`da_rut`) nhưng vẫn còn 5 clip trong manifest (`I-004`), `P035`/`P039` thiếu phiếu (`I-001`, `I-002`), `C001` gán sai người (`I-003`), `C026` thiếu tick `rut_lai` (`I-005`), `C045` do nhân viên tick hộ (`I-006`).
  2. **Lộ danh tính cá nhân PII (`I-014`–`I-018`):** lộ tên thật (`Nguyen_Van_An_ngap.mp4`, `tran.thi.binh_dms03.mp4`), tọa độ GPS (`cab_2252.mp4`, `cab_2078.mp4`) và biển số xe (`cab_2276.mp4`).
  3. **Rò rỉ chia tập & hụt ma trận phủ (`I-007`–`I-013`):** 3 ảnh synthetic nằm trong tập `test` (`I-007`–`I-009`), `P002` rò rỉ giữa `train` và `test` (`I-010`), 3 ô khẩu trang (`dem_ir`, `nang_gat`, `ham`) chưa đủ mục tiêu 10 clip thật (`I-011`–`I-013`).
  4. **Lỗi gán nhãn OMS ảnh hưởng chất lượng model (`I-041`–`I-054`):** sai ghế và trùng ghế (`I-041`, `I-051`, `I-053`), gán nhầm `child` ở ghế lái (`I-042`), thiếu `belt` (`I-043`), đoán `belt=fastened` khi bị che ngực (`I-052`), thiếu hoặc trùng hoặc phủ tay mặt nạ dây an toàn (`I-044`–`I-046`), thiếu/đảo/lỗi trạng thái/thiếu scope pose (`I-047`–`I-050`), và bỏ sót hoàn toàn nhãn `person` + pose cho trẻ trong `child_seat` (`I-054`).
- Việc phải xong trước khi gửi khách:
  1. Xóa vĩnh viễn 5 clip và nhãn của `P021` (`I-004`); cách ly các clip thiếu/lỗi phiếu (`I-001`–`I-003`, `I-005`–`I-006`) tới khi có phiếu hợp lệ.
  2. Ẩn danh tên file, xóa toàn bộ tọa độ GPS và biển số xe trong `manifest.csv` và `chia_tap.csv` (`I-014`–`I-018`).
  3. Chuyển `syn_0001..0003` khỏi `test`, gom `P002` về một tập (`I-007`–`I-010`), và thu bổ sung đủ 15 clip thật cho 3 ô `khau_trang` còn thiếu (`I-011`–`I-013`).
  4. Sửa toàn bộ nhãn OMS (`I-041`–`I-054`) và hoàn tất tích hợp kiểm tra + sửa lỗi DMS từ nhánh `feat/dms-hai`, sau đó chạy lại `src/kiem_cabin.py` để xác nhận hết lỗi mức `cao` trước khi bàn giao.
