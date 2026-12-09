# Nhờ trợ lý AI viết quy tắc kiểm tra — TODO-4 (`ear_vs_nhan`, EAR theo từng clip)

- **Người thực hiện:** Đinh Hồng Hải (`2A202603096`) · Nhóm `vtv24h` (`L2A`)
- **Quy tắc chọn viết:** `TODO-4` — Đối chiếu chỉ số mở mắt EAR (Bài 3 Facial Landmark 50) với nhãn `eye` (DMS Day 21) theo ngưỡng riêng của từng clip (`quy_tac = ear_vs_nhan`).
- **Cam kết bảo mật dữ liệu:** Không dán ảnh mặt, video hay thông tin cá nhân thực vào trợ lý AI; chỉ cung cấp schema bảng, tên cột và các dòng tọa độ giả danh hóa (tạo mô phỏng).

---

## 1. Prompt đủ 4 phần gửi trợ lý AI

### Phần 1 — Dữ liệu vào
- Tệp `dms/frames.csv` (30 fps, chỉ số frame bắt đầu từ 0, đoạn `start-end` tính cả hai đầu): các cột `clip, frame, face_x1, face_y1, face_x2, face_y2, eye, mouth, head, gaze, can_review`.
- Tệp `dms/face_points.csv`: các cột `clip, frame, group, skeleton, point_id, x, y, occluded, outside`.
- Ví dụ vài dòng tọa độ đã giả danh hóa (mắt trái 8 điểm `14–21` của 1 frame):
  ```csv
  clip,frame,group,skeleton,point_id,x,y,occluded,outside
  demo_01,0,F1,mattrai,14,560.0,330.0,0,0
  demo_01,0,F1,mattrai,15,570.0,324.0,0,0
  demo_01,0,F1,mattrai,17,590.0,324.0,0,0
  demo_01,0,F1,mattrai,18,600.0,330.0,0,0
  demo_01,0,F1,mattrai,19,590.0,336.0,0,0
  demo_01,0,F1,mattrai,21,570.0,336.0,0,0
  ```
- Có sẵn hàm tiện ích từ `src/cabin_chuan.py` và `src/kiem_cabin.py`:
  - `diem_dung_duoc(L, clip, frame)` trả về `dict point_id -> (x, y)` cho các điểm có tọa độ và `outside == "0"`.
  - `ear_mat(diem, mat)` với `mat` là `"mattrai"` hoặc `"matphai"`, trả `float` hoặc `None` nếu thiếu điểm.
  - `runs(day_bool)` trả về list các đoạn `(start, end)` liên tiếp `True` (tính cả hai đầu).

### Phần 2 — Quy tắc (chép từ guideline Day 21 & Day 23)
- Bài 3 (Facial Landmark 50, trái/phải tính theo ảnh):
  - `mattrai`: điểm `14–21`, tính EAR trên 6 điểm: 2 khoé `(14, 18)` và 2 cặp đứng `(15, 21)`, `(17, 19)`.
  - `matphai`: điểm `22–29`, tính EAR trên 6 điểm: 2 khoé `(22, 26)` và 2 cặp đứng `(23, 29)`, `(25, 27)`.
- Ngưỡng mở mắt **phải tính riêng cho từng clip** (không dùng ngưỡng cứng 0,2 vì người đeo kính có EAR lúc mở thấp hơn ~0,21):
  - Mức mắt mở của clip = trung vị (`statistics.median`) các giá trị EAR hợp lệ (`!= None`) ở các frame có nhãn `eye == "open"` của chính clip đó, tính riêng từng mắt.
- Điều kiện gắn cờ: xét **riêng từng mắt**, tìm các đoạn liên tiếp có độ dài `>= 5` frame mà nhãn `eye == "open"` nhưng `EAR < 45%` mức mắt mở của mắt đó. Nếu hai mắt cùng báo đoạn trùng/giao nhau thì gộp thành 1 cờ gọn kèm chi tiết từng mắt.
- Mỗi cờ chỉ là câu hỏi để người kiểm mở video xác nhận: nhãn `eye` sai (mắt nhắm thật) hay điểm Bài 3 sai (lóa kính).

### Phần 3 — Kết quả ra
- Gọi hàm `flag(phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet)` để thêm dòng vào report CSV (`ket-qua/report_CAB-B01.csv`) gồm 7 cột:
  - `phan = "dms"`
  - `doi_tuong = clip`
  - `vi_tri = f"{start}-{end}"` (frame, tính cả hai đầu)
  - `quy_tac = "ear_vs_nhan"`
  - `muc = "cao"`
  - `bai = "DMS × Bài 3"`
  - `chi_tiet`: nêu rõ mắt bị tụt EAR, EAR trung bình đoạn và mức mở (trung vị) của clip.

### Phần 4 — Ràng buộc
- Chỉ dùng thư viện chuẩn Python (`statistics`, `math`, `csv`) và các hàm có sẵn trong `cabin_chuan.py`.
- Không đọc ảnh/video trực tiếp trong hàm QC.
- Giữ code ngắn gọn, rõ ràng, không làm hỏng các hàm khác trong `src/kiem_cabin.py`.

---

## 2. Chỗ phải sửa lại từ bản nháp AI sinh ra

Khi kiểm tra bản nháp code ban đầu AI đề xuất so với guideline và dữ liệu thực tế (`CAB-L01`, `CAB-B01`), đã phát hiện và sửa **3 điểm quan trọng**:

1. **Tách riêng trung vị và kiểm tra từng mắt thay vì lấy trung bình hai mắt:**
   - Bản nháp AI ban đầu lấy `ear = (ear_trai + ear_phai) / 2` rồi so với 1 trung vị chung. Cách này **bỏ lọt** ca chỉ 1 mắt bị lóa kính/lệch điểm (như `cab_1003` frame `154–171` trên `CAB-B01`, nơi chỉ `mattrai` tụt xuống `~0,040` trong khi `matphai` vẫn `~0,218` — nếu lấy trung bình 2 mắt thì EAR ≈ `0,129 > 45% × 0,214 = 0,096` và bị sót hoàn toàn).
   - **Đã sửa:** Tính `median` và kiểm `EAR < 0.45 * median` độc lập cho `mattrai` và `matphai`, sau đó gộp các đoạn giao/liền nhau giữa hai mắt để mỗi sự cố sinh 1 cờ rõ ràng.
2. **An toàn khi thiếu điểm hoặc toàn bộ clip không có frame `eye=open`:**
   - Bản nháp ban đầu gọi `statistics.median(open_vals)` không kiểm tra rỗng (`StatisticsError`) và so sánh trực tiếp `v < thresh` khi `ear_mat(...)` trả về `None` (`TypeError` ở các frame có điểm `outside=1`).
   - **Đã sửa:** Bỏ qua mắt nếu `not open_vals[mat]` và kiểm tra `ear_by_eye[mat][i] is not None` trước khi so ngưỡng.
3. **Độ dài đoạn và chỉ số frame thực tế:**
   - Bản nháp ban đầu lấy trực tiếp chỉ số mảng `(i0, i1)` làm số frame và kiểm `i1 - i0 >= 5` (lệch 1 frame, đòi hỏi 6 frame mới báo thay vì `>= 5` frame tính cả hai đầu).
   - **Đã sửa:** Đổi sang `a, b = int(frs[i0]["frame"]), int(frs[i1]["frame"])` và kiểm `b - a + 1 >= 5`.

---

## 3. Bộ thử nghiệm trước khi tin (5 ca SAI cố ý & 5 ca ĐÚNG)

Toàn bộ 10 ca thử được cài đặt tự động hóa và kiểm chứng bằng lệnh:
```sh
python -m unittest -v tests/test_qc.py
```
(hàm `DmsAndBai3ChecksTest.test_todo4_ear_5_sai_va_5_dung` trong `tests/test_qc.py`).

### 3.1 Kết quả 5 ca SAI cố ý (mục tiêu: **5/5 cờ**)

| Ca | Mô tả dữ liệu thử giả danh hóa | Kỳ vọng | Thực tế | Kết quả |
| --- | --- | --- | --- | --- |
| **S1** | `s1`: cả 2 mắt `eye=open`, nền mở `0.30`, đoạn `10–15` (6 frame) tụt về `0.05` | 1 cờ (`10-15`) | 1 cờ (`ear_vs_nhan`, `10-15`) | Đạt |
| **S2** | `s2`: chỉ `mattrai` tụt xuống `0.04` trong đoạn `10–17` (8 frame, mô phỏng lóa kính 1 mắt), `matphai` giữ nguyên `0.22` | 1 cờ (`10-17`) | 1 cờ (`ear_vs_nhan`, `10-17`) | Đạt |
| **S3** | `s3`: chỉ `matphai` tụt xuống `0.10` (`< 0.45 × 0.30 = 0.135`) đúng ngưỡng biên 5 frame (`12–16`) | 1 cờ (`12-16`) | 1 cờ (`ear_vs_nhan`, `12-16`) | Đạt |
| **S4** | `s4`: người đeo kính có EAR mở thấp `0.20`, đoạn `8–14` (7 frame) tụt xuống `0.06` (`< 0.09`) | 1 cờ (`8-14`) | 1 cờ (`ear_vs_nhan`, `8-14`) | Đạt |
| **S5** | `s5`: đoạn tụt EAR nằm sát cuối clip `25–29` (đúng 5 frame, kiểm tra không bị rớt biên cuối `runs()`) | 1 cờ (`25-29`) | 1 cờ (`ear_vs_nhan`, `25-29`) | Đạt |

**Tổng bộ SAI:** **5/5 cờ** (`ear_vs_nhan`), 0 ca bỏ lọt.

### 3.2 Kết quả 5 ca ĐÚNG (mục tiêu: **0/5 cờ**)

| Ca | Mô tả dữ liệu thử giả danh hóa | Kỳ vọng | Thực tế | Kết quả |
| --- | --- | --- | --- | --- |
| **D1** | `d1`: người đeo kính, EAR lúc mở thấp ổn định `0.21` suốt 30 frame (bẫy ngưỡng cứng `0.20`) | 0 cờ | 0 cờ | Đạt |
| **D2** | `d2`: chớp mắt ngắn chỉ 4 frame (`10–13`, `< 5` frame) với EAR `0.05` trong khi `eye=open` | 0 cờ | 0 cờ | Đạt |
| **D3** | `d3`: mắt nhắm thật 10 frame (`10–19`, EAR `0.05`) và nhãn đã gán đúng `eye=closed` | 0 cờ | 0 cờ | Đạt |
| **D4** | `d4`: mắt bị che 10 frame (`10–19`, EAR `0.05`) và nhãn đã gán đúng `eye=occluded` | 0 cờ | 0 cờ | Đạt |
| **D5** | `d5`: thiếu điểm mắt (`outside=1` / không có tọa độ) trong 10 frame (`10–19`) dù `eye=open` | 0 cờ | 0 cờ | Đạt |

**Tổng bộ ĐÚNG:** **0/5 cờ**, 0 cờ nhầm.

### 3.3 Đối chiếu thêm trên dữ liệu thật của lab
- Trên `luyen/CAB-L01`: bắt đúng `cab_9004` (`142-159`, `nhan_mat_sai`), **0 cờ nhầm** trên `cab_9002` (đeo kính, `ear_thap_do_kinh`).
- Trên `lo/CAB-B01`: bắt đúng 2 ca `cab_1003` (`154-171`, chỉ `mattrai` ~ `0.040`) và `cab_1004` (`92-109`, cả 2 mắt ~ `0.053–0.063`), đã mở ảnh xác nhận trực tiếp bằng `src/xem.py`.
