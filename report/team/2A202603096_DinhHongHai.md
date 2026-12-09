# Báo cáo cá nhân · Day 23

- **MSSV:** 2A202603096
- **Họ và tên:** Đinh Hồng Hải
- **Tên nhóm:** vtv24h (`L2A`)

## Phần việc và bằng chứng

1. **Hoàn thiện phần DMS & Bài 3 trong `src/kiem_cabin.py`:**
   - **`todo3_dms_su_kien_vs_frame(L)`**: đối chiếu hai chiều `events.csv` ↔ `frames.csv` (`su_kien_vs_frame`, `frame_thieu_su_kien` có chuẩn hóa khoảng `min-max` để không cờ nhầm sự kiện gõ ngược), phát hiện nhãn ngoài `GIA_TRI` (`gia_tri_khong_hop_le`) và hai sự kiện cùng loại chồng nhau (`chong_lan`).
   - **`todo4_dms_ear(L)`**: tính EAR riêng cho từng mắt (`mattrai` 14–21 và `matphai` 22–29), lấy ngưỡng mở mắt bằng trung vị EAR lúc `eye=open` của chính clip đó, cờ đoạn ≥ 5 frame `eye=open` mà `EAR < 45%` mức mở (`ear_vs_nhan`) và gộp các đoạn trùng giữa hai mắt.
   - **`todo5_bai3_cau_truc(L)`**: kiểm tra lặp `point_id` trong group (`trung_point_id`), thiếu hoàn toàn skeleton (`thieu_skeleton`, không cờ nhầm điểm `outside=1` do đeo khẩu trang), xung đột vừa `occluded=1` vừa `outside=1` (`occ_va_out`), và đảo trái/phải theo ảnh (`dao_trai_phai`).
   - **Hai nhóm quy tắc điểm cộng (+5 điểm):**
     - `tuychon_dms_mar_kich_ban(L)`: kiểm tra `mar_vs_nhan` (ngưỡng `MAR > 0,50` liên tục ≥ 10 frame khi `mouth != yawn` để bắt ngáp bỏ sót mà không cờ nhầm nói chuyện) và `lech_kich_ban` (cờ cấp clip `vi_tri` trống, so `events.csv` với `su_kien_ky_vong` trong `kich_ban.csv`).
     - `tuychon_bai3_vi_tri(L)`: kiểm tra điểm ngoài hộp mặt (`diem_ngoai_hop`), nhảy cả skeleton > 10% bề rộng mặt bằng trung vị dịch chuyển từng điểm (`nhay_diem`, loại nhiễu từ chuyển trạng thái `dao_trai_phai`, 1 điểm văng ngoài hộp và frame quay lại sau 1-frame spike), và thứ tự dọc `thu_tu_doc` (có ngoại lệ hình học hợp lệ cho camera `taplo` khi `head=up`).
2. **Kiểm chứng trên lô luyện `luyen/CAB-L01` và unit test (`tests/test_qc.py`):**
   - Chạy `src/kiem_cabin.py` và `src/cham_report.py` trên `luyen/CAB-L01`: toàn bộ phần **DMS bắt buộc đạt 100% recall (8/8)** và **0 cờ nhầm** (không dính `ear_thap_do_kinh` ở `cab_9002`, không dính `khau_trang_outside` ở `cab_9004`); phần **DMS điểm cộng Bài 3 đạt 100% recall (2/2)** (`diem_ngoai_hop`, `nhay_diem`).
   - Bổ sung lớp `DmsAndBai3ChecksTest` trong `tests/test_qc.py` (bao gồm bộ kiểm thử 5 ca sai / 5 ca đúng cho `TODO-4`), đạt 14/14 unit tests trên nhánh riêng và **17/17 unit tests pass** sau khi ghép toàn bộ vào `main`.
3. **Quy tắc nhờ AI & bộ thử 5 sai / 5 đúng (`ket-qua/prompt_ai.md`):**
   - Soạn đủ 4 phần prompt theo mẫu cho quy tắc `TODO-4` (`ear_vs_nhan`), ghi nhận rõ 3 điểm phải sửa lại từ bản nháp AI (tách kiểm tra riêng từng mắt thay vì trung bình 2 mắt, xử lý an toàn `None`/danh sách rỗng, tính độ dài đoạn `b - a + 1 >= 5` theo số frame thực), chạy kiểm chứng tự động đạt đúng **5/5 cờ** ở bộ sai và **0/5 cờ** ở bộ đúng.
4. **Mở ảnh bằng `src/xem.py` & xác nhận cờ DMS/Bài 3 trên lô `lo/CAB-B01` (`ket-qua/issue_list.csv`, `ket-qua/issue/`):**
   - Quét toàn bộ **8 clip / 2.880 frame / 11 sự kiện** của `CAB-B01` → sinh **20 cờ DMS & Bài 3** (14 cờ mức `cao`, 6 cờ mức `tb`), quy về **15 vấn đề gốc (`I-022`–`I-036`)**; mở biểu đồ EAR/MAR và ảnh frame trực tiếp, lưu **14 ảnh bằng chứng** vào `ket-qua/issue/` và xác nhận **20/20 cờ là `loi_that`**.
   - Kiểm tay đối chứng & ngoài cờ (`I-037`–`I-040`): xác nhận **4 nhóm mẫu `hop_le`** (camera táp-lô `head=up` ở `cab_1006`, nói chuyện `MAR ≤ 0,295` ở `cab_1005`, khẩu trang môi `Outside` ở `cab_1007`, và 5 đoạn/frame sạch không bị cờ ở `cab_1003`/`cab_1008`).
   - Trạng thái phối hợp: đã đẩy phần DMS lên nhánh `feat/dms-hai` và được Vũ Văn Đằng (2A202603046) tích hợp cùng phần OMS của Bùi Thảo Linh (2A202603093) vào `main`; đã hoàn tất kiểm chéo phần OMS, Ô 4 `report/team/group_report.md` và `ket-qua/report_CAB-B01.csv` (**69 cờ**).

## Điều rút ra

1. **Ca "cờ đúng nhưng phải mở ảnh mới biết sửa ở đâu" (`I-026` vs `I-028`):**
   - Cả `cab_1003` (`154-171`, `I-026`) và `cab_1004` (`92-109`, `I-028`) đều bị quy tắc `ear_vs_nhan` gắn cờ mức `cao`. Tuy nhiên khi mở ảnh bằng `src/xem.py`:
     - Ở `cab_1003` f160, mắt trái tài xế **vẫn mở bình thường**, trên mắt kính trái có đốm sáng lóa khiến 8 điểm landmark `mattrai` (14–21) bị dính bẹp thành đường thẳng (`EAR ~ 0,040`), trong khi `matphai` vẫn `~0,218`. Do đó phải **giữ nguyên nhãn `eye=open` và đặt lại điểm Bài 3**, đồng thời thấy rõ vì sao phải tính EAR riêng từng mắt thay vì trung bình hai mắt.
     - Ngược lại, ở `cab_1004` f100, cả hai mắt **nhắm kín thực sự** (`EAR ~ 0,053–0,063`), điểm Bài 3 đặt đúng, nên phải **sửa nhãn `eye=closed`**. Nếu sửa hàng loạt theo cờ mà không mở ảnh sẽ phá hỏng dữ liệu đúng của `cab_1003`.
2. **Giới hạn quy tắc tự động và giá trị của mẫu đối chứng hợp lệ (`I-037`, `I-038`):**
   - Quy tắc hình học `thu_tu_doc` (mắt < mũi < miệng theo trục y ảnh) không còn đúng khi tài xế ngẩng đầu nhìn trần dưới góc camera táp-lô (`cab_1006`, `122-188`, `I-037`). Tương tự, đặt ngưỡng MAR quá thấp sẽ cờ nhầm người nói chuyện (`cab_1005`, `MAR ~ 0,295`, `I-038`). Ngoài ra, script vẫn có thể bỏ lọt các lỗi tinh tế như hộp mặt hơi lỏng, lệch nhãn `gaze` khi `head` không quay rõ, hoặc lóa kính nhẹ làm giảm EAR nhưng chưa xuống dưới ngưỡng 45% — đây là các giới hạn cần đưa vào mục 3 Ô 4.
