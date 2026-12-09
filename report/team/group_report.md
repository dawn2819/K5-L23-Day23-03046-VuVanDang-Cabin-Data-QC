# Hồ sơ gói dữ liệu cabin GĐ2 — Ô 4: QC tự động (lô CAB-B01)

Người lập: Bùi Thảo Linh (2A202603093) · Tích hợp & kiểm chéo: Vũ Văn Đằng (2A202603046), Đinh Hồng Hải (2A202603096)   Ngày: 2026-12-09   Guideline: Day21-DMS Gán nhãn và kiểm tra · Day22-OMS và kiểm tra

## 1. Máy quét gì
| Phần | Số mục quét | Số cờ | Cờ mức cao |
|---|---|---|---|
| Hồ sơ (manifest, phiếu, chia tập, ma trận) | 354 dòng manifest · 56 phiếu · 354 dòng chia tập · 15 ô ma trận | 29 | 26 |
| DMS (frame, sự kiện, Bài 3) | 8 clip / 2880 frame · 11 sự kiện · 143695 dòng face_points | 20 | 14 |
| OMS (Bài 1, 2, 4) | 40 ảnh / 264 nhãn COCO · 1632 dòng pose | 20 | 10 |

Tổng số cờ trong `ket-qua/report_CAB-B01.csv`: **69 cờ** (**50 cờ mức `cao`**, 14 `tb`, 5 `thap`).

## 2. Người xem gì
- Đã mở ảnh/video/đối chiếu bảng: toàn bộ **69/69 cờ** trên `ket-qua/report_CAB-B01.csv` (gồm **29/29 cờ Hồ sơ** đối chiếu trên `manifest.csv`, `phieu_dong_y.csv`, `chia_tap.csv`, `nguoi_tham_gia.csv`, `muc_tieu.json`; **20/20 cờ DMS/Bài 3** mở frame và biểu đồ EAR/MAR bằng `src/xem.py` với 14 ảnh bằng chứng `ket-qua/issue/dms_*.png`; **20/20 cờ OMS** gồm toàn bộ **10/10 cờ OMS mức `cao`** và 10/10 cờ nâng cao `tb`/`thap` mở bằng `src/xem.py` với 23 ảnh `ket-qua/issue/oms_*.png`). Tổng cộng ghi nhận **62 dòng** đã xác nhận trong `ket-qua/issue_list.csv` (`I-001`–`I-021` Hồ sơ, `I-022`–`I-040` DMS, `I-041`–`I-062` OMS).
- Trong số đã mở (**69 cờ** của `report_CAB-B01.csv`): **65 cờ trỏ tới lỗi thật**, **4 cờ hợp lệ** (`ghe_tre_khong_tre` mức thấp ở các ghế trẻ em thực sự trống: `I-055`–`I-058`) → **precision ước lượng = 94,2%** (`65/69`). Riêng các cờ bắt buộc mức **`cao`**: **50/50 = 100%** (`26/26` Hồ sơ + `14/14` DMS + `10/10` OMS).
- Mẫu kiểm tay ngoài cờ (ảnh/clip/dòng KHÔNG bị cờ): **11 nhóm mẫu** (`I-019`–`I-021` gồm bẫy `GPS tắt khi thu`, đại diện 54 dòng `synth` không phiếu, 10 dòng `real` sạch; `I-037`–`I-040` gồm góc camera táp-lô `head=up` ở `cab_1006`, nói chuyện `MAR ≤ 0,295` ở `cab_1005`, khẩu trang `Outside` ở `cab_1007` và 5 đoạn/frame sạch; `I-059`–`I-062` gồm khoanh tay ảnh 24, `UNCERTAIN_SCOPE` ảnh 29, người lớn bế trẻ ảnh 7 và 5 ảnh OMS sạch `1, 2, 16, 25, 34`), phát hiện **0 lỗi bỏ lọt trực tiếp** (riêng `cab_2053.mp4` ở `I-021` ghi nhận lệch phụ kiện giữa kịch bản `DMS-07` và `nguoi_tham_gia.csv`) → **ước lượng lỗi lọt ≈ 0%** trên các mẫu đã kiểm.

## 3. Rủi ro đã biết (nói thật phần còn lọt)
- Loại lỗi script không thấy được:
  - **Hồ sơ:** ma trận phủ đếm theo `phu_kien` mặc định trong `nguoi_tham_gia.csv` chứ chưa kiểm độ khớp với phụ kiện thực tế của kịch bản từng clip (ví dụ `cab_2053.mp4` là `DMS-07` đeo khẩu trang nhưng `P047` ghi `phu_kien=khong`, `I-021`); đồng thời chưa kiểm chứng tự động nếu cột `person_id` bị gán nhầm sang người khác nhưng trùng khớp mã phiếu.
  - **DMS & Bài 3:** hộp mặt hơi lỏng/lệch nhẹ nhưng điểm vẫn nằm trong hộp; nhãn `gaze`/`head` lệch nhẹ khi hướng đầu không rõ ràng; hoặc lóa kính nhẹ làm tụt EAR nhưng chưa xuống dưới ngưỡng 45% mức mở.
  - **OMS:** sai lệch kích thước hộp `person`/`child_seat`/`item` lỏng hoặc khít (box drift), bỏ sót hoàn toàn nhãn `person`/`item` ngoài `child_seat`, nhầm `age` (adult/child) ở ghế sau (S2–S5) hoặc mặt nạ `seatbelt` `lap` thiếu/lệch nhẹ chưa chạm ngưỡng trùng >30%.
- Quy tắc còn báo nhầm nhiều:
  - `ghe_tre_khong_tre` (mức `thap`): sinh 5 cờ trong đó **4/5 là ghế trẻ em trống hợp lệ** (`I-055`–`I-058`), chỉ 1/5 là bỏ sót nhãn trẻ thật (`I-054`, ảnh 36). Tuy nhiên vẫn cần giữ ở mức `thap` để nhắc người kiểm mở ảnh vì không thể phân biệt ghế trống và thiếu nhãn trẻ chỉ từ tọa độ box.
  - `seat_theo_hong` / `lech_kich_ban` / `ear_vs_nhan` có thể cùng xuất hiện với các quy tắc gốc (`trung_ghe` ở ảnh 3 `I-041`; `su_kien_qua_ngan`/`chong_lan`/`frame_thieu_su_kien` ở `I-027`, `I-030`, `I-034`; `su_kien_vs_frame` ở `I-028`) giúp truy ra đúng nguyên nhân gốc, nhưng cần đối chiếu ảnh/bảng để không sửa nhầm vị trí (như `I-026` phải sửa điểm Bài 3 thay vì nhãn `eye`).

## 4. Quyết định lô: Rework
- Quyết định: **Rework** (không Release; giữ dữ liệu để sửa nhãn/hồ sơ và thu bổ sung trước khi giao khách hoặc đưa vào train/test).
- Lý do (dẫn mã issue):
  1. **Vi phạm pháp lý & đồng ý (`I-001`–`I-006`):** `P021` đã rút đồng ý (`da_rut`) nhưng vẫn còn 5 clip trong manifest (`I-004`), `P035`/`P039` thiếu phiếu (`I-001`, `I-002`), `C001` gán sai người (`I-003`), `C026` thiếu tick `rut_lai` (`I-005`), `C045` do nhân viên tick hộ (`I-006`).
  2. **Lộ danh tính cá nhân PII (`I-014`–`I-018`):** lộ tên thật (`Nguyen_Van_An_ngap.mp4`, `tran.thi.binh_dms03.mp4`), tọa độ GPS (`cab_2252.mp4`, `cab_2078.mp4`) và biển số xe (`cab_2276.mp4`).
  3. **Rò rỉ chia tập & hụt ma trận phủ (`I-007`–`I-013`):** 3 ảnh synthetic nằm trong tập `test` (`I-007`–`I-009`), `P002` rò rỉ giữa `train` và `test` (`I-010`), 3 ô khẩu trang (`dem_ir`, `nang_gat`, `ham`) chưa đủ mục tiêu 10 clip thật (`I-011`–`I-013`).
  4. **Lỗi nhãn & sự kiện DMS / Bài 3 (`I-022`–`I-036`):** lệch/thiếu/trùng/ngược sự kiện và thiếu giá trị `gaze` (`I-022`, `I-024`, `I-027`, `I-029`, `I-030`, `I-034`, `I-036`), gán sai nhãn `eye` khi nhắm mắt (`I-028`), đảo trái/phải theo ảnh (`I-025`), thiếu skeleton (`I-032`), lặp `point_id` (`I-031`), xung đột `occ_va_out` (`I-033`), lệch/văng điểm Bài 3 do nhảy điểm, ngoài hộp mặt hoặc lóa kính (`I-023`, `I-026`, `I-035`).
  5. **Lỗi gán nhãn OMS ảnh hưởng chất lượng model (`I-041`–`I-054`):** sai ghế và trùng ghế (`I-041`, `I-051`, `I-053`), gán nhầm `child` ở ghế lái (`I-042`), thiếu `belt` (`I-043`), đoán `belt=fastened` khi bị che ngực (`I-052`), thiếu/trùng/phủ tay mặt nạ dây an toàn (`I-044`–`I-046`), thiếu/đảo/lỗi trạng thái/thiếu scope pose (`I-047`–`I-050`), và bỏ sót hoàn toàn nhãn `person` + pose cho trẻ trong `child_seat` (`I-054`).
- Việc phải xong trước khi gửi khách:
  1. Xóa vĩnh viễn 5 clip và nhãn của `P021` (`I-004`); cách ly các clip thiếu/lỗi phiếu (`I-001`–`I-003`, `I-005`–`I-006`) tới khi có phiếu hợp lệ.
  2. Ẩn danh tên file, xóa toàn bộ tọa độ GPS và biển số xe trong `manifest.csv` và `chia_tap.csv` (`I-014`–`I-018`).
  3. Chuyển `syn_0001..0003` khỏi `test`, gom `P002` về một tập (`I-007`–`I-010`), và thu bổ sung đủ 15 clip thật cho 3 ô `khau_trang` còn thiếu (`I-011`–`I-013`).
  4. Sửa toàn bộ nhãn/sự kiện DMS & Bài 3 (`I-022`–`I-036`) và toàn bộ nhãn OMS (`I-041`–`I-054`), giữ nguyên các ca ngoại lệ hợp lệ (`I-019`–`I-021`, `I-037`–`I-040`, `I-055`–`I-062`), sau đó chạy lại `src/kiem_cabin.py` để xác nhận sạch lỗi mức `cao` trước khi bàn giao.
