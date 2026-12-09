"""Tests for the Day 23 grading and viewer regressions."""

import csv
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import cham_report as grade
import kiem_cabin as qc
import xem


class GradingTest(unittest.TestCase):
    def setUp(self):
        self.truth = [
            {"ma": "a", "phan": "dms", "doi_tuong": "test", "vi_tri": "12-16",
             "loai": "nhan_mat_sai", "la_loi": "1", "mo_ta": "test"},
            {"ma": "b", "phan": "dms", "doi_tuong": "test", "vi_tri": "13-18",
             "loai": "trung_point_id", "la_loi": "1", "mo_ta": "test"},
        ]

    def flag(self, rule, position="14"):
        return {"phan": "dms", "doi_tuong": "test", "vi_tri": position, "quy_tac": rule}

    def test_overlapping_location_does_not_match_other_type(self):
        result = grade.cham([self.flag("unknown")], self.truth)
        self.assertFalse(result[2])
        self.assertEqual(result[5][grade.BAT_BUOC], 1)
        result = grade.cham([self.flag("ear_vs_nhan")], self.truth)
        self.assertEqual(result[4][grade.BAT_BUOC], 1)

    def test_duplicate_and_clip_warning_do_not_increase_recall(self):
        result = grade.cham([self.flag("ear_vs_nhan"), self.flag("ear_vs_nhan"), self.flag("ear_vs_nhan", "")],
                            self.truth)
        self.assertEqual(result[4][grade.BAT_BUOC], 1)
        self.assertEqual(result[5][grade.BAT_BUOC], 1)
        self.assertEqual(result[-1], 1)

    def test_optional_false_positive_does_not_lower_required_precision(self):
        result = grade.cham([self.flag("ear_vs_nhan"), {"phan": "oms", "doi_tuong": "99", "vi_tri": "ann=99", "quy_tac": "ghe_tre_khong_tre"},
                             self.flag("mar_vs_nhan", "99")], self.truth)
        self.assertEqual(result[5][grade.BAT_BUOC], 0)
        self.assertEqual(result[5][grade.DIEM_CONG], 2)

    def test_csv_bom_and_invalid_position(self):
        with tempfile.TemporaryDirectory() as directory:
            file = Path(directory) / "report.csv"
            with file.open("w", encoding="utf-8-sig", newline="") as stream:
                writer = csv.DictWriter(stream, fieldnames=sorted(grade.COT_REPORT))
                writer.writeheader()
                writer.writerow(self.flag("ear_vs_nhan"))
            self.assertEqual(grade.doc_bang(file, grade.COT_REPORT), [self.flag("ear_vs_nhan")])
            file.write_text("phan,doi_tuong,vi_tri,quy_tac\ndms,test,bad,ear_vs_nhan\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "khoảng a-b"):
                grade.doc_bang(file, grade.COT_REPORT)

    def test_report_comparison_ignores_order_and_preserves_counts_and_evidence(self):
        a = {**self.flag("ear_vs_nhan"), "muc": "cao", "bai": "Day 23", "chi_tiet": "a"}
        b = {**a, "vi_tri": "16"}
        self.assertEqual(grade.doi_chieu_report([a, b], [b, a]), (0, 0))
        self.assertEqual(grade.doi_chieu_report([a, b], [a, a]), (1, 1))
        self.assertEqual(grade.doi_chieu_report([a], [{**a, "muc": "tb"}]), (1, 1))

    def test_thresholds_are_closed_at_lower_bound(self):
        for recall, precision, points in ((.85, .75, 40), (.7, .6, 28), (.5, .4, 15), (.499, .399, 0)):
            self.assertEqual(grade.diem_script(recall, precision), points)


class StudentToolsTest(unittest.TestCase):
    def test_missing_age_can_be_reported_alongside_duplicate_seat(self):
        with patch.object(qc, "FLAGS", []):
            qc.oms_bai1_co_ban({"ten_lop": {1: "person"}, "anh": {1: [
                {"id": 1, "category_id": 1, "attributes": {"seat": "S1", "belt": "fastened"}},
                {"id": 2, "category_id": 1, "attributes": {"seat": "S1", "age": "adult", "belt": "fastened"}},
            ]}})
            self.assertEqual({flag["quy_tac"] for flag in qc.FLAGS}, {"thieu_thuoc_tinh", "trung_ghe"})

    def test_ffmpeg_no_output_is_an_error(self):
        with patch.dict(sys.modules, {"cv2": None}), patch.object(
            xem.subprocess, "run", return_value=SimpleNamespace(returncode=0, stdout=b"", stderr=b"")
        ):
            with self.assertRaisesRegex(ValueError, "Không đọc được frame 9999"):
                xem.doc_frame("test.mp4", 9999)


class HosoChecksTest(unittest.TestCase):
    def _phieu(self, consent_id, person_id, **overrides):
        row = {
            "consent_id": consent_id, "person_id": person_id, "phien_ban": "v2",
            "muc_dich": "1", "du_lieu": "1", "thoi_han": "1",
            "rut_lai": "1", "lien_he": "1", "don_vi": "1",
            "nguoi_tick": "nguoi_tham_gia", "trang_thai": "hieu_luc", "ngay_rut": "",
        }
        row.update(overrides)
        return row

    def test_todo1_hoso_phieu_rules_and_synth_skip(self):
        lot = {
            "manifest": [
                {"file": "syn_0001.png", "person_id": "SYN-0001", "source": "synth", "consent_id": ""},
                {"file": "ok.mp4", "person_id": "P001", "source": "real", "consent_id": "C001"},
                {"file": "missing.mp4", "person_id": "P002", "source": "real", "consent_id": ""},
                {"file": "not_found.mp4", "person_id": "P003", "source": "real", "consent_id": "C999"},
                {"file": "wrong_person.mp4", "person_id": "P002", "source": "real", "consent_id": "C001"},
                {"file": "withdrawn.mp4", "person_id": "P004", "source": "real", "consent_id": "C004"},
                {"file": "missing_tick.mp4", "person_id": "P005", "source": "real", "consent_id": "C005"},
                {"file": "staff_tick.mp4", "person_id": "P006", "source": "real", "consent_id": "C006"},
            ],
            "phieu": {
                "C001": self._phieu("C001", "P001"),
                "C004": self._phieu("C004", "P004", trang_thai="da_rut"),
                "C005": self._phieu("C005", "P005", rut_lai="0"),
                "C006": self._phieu("C006", "P006", nguoi_tick="nhan_vien"),
            },
        }
        with patch.object(qc, "FLAGS", []):
            qc.todo1_hoso_phieu(lot)
            got = {(f["doi_tuong"], f["vi_tri"], f["quy_tac"]) for f in qc.FLAGS}
        self.assertEqual(got, {
            ("missing.mp4", "consent_id", "thieu_phieu"),
            ("not_found.mp4", "consent_id", "phieu_khong_ton_tai"),
            ("wrong_person.mp4", "consent_id", "phieu_sai_nguoi"),
            ("withdrawn.mp4", "consent_id", "phieu_khong_hop_le"),
            ("missing_tick.mp4", "consent_id", "phieu_khong_hop_le"),
            ("staff_tick.mp4", "consent_id", "phieu_khong_hop_le"),
        })

    def test_todo2_chia_tap_and_ma_tran(self):
        lot = {
            "manifest": [
                {"file": "syn_0001.png", "person_id": "SYN-1", "source": "synth", "light": "ngay"},
                {"file": "a.mp4", "person_id": "P001", "source": "real", "light": "ngay"},
                {"file": "b.mp4", "person_id": "P001", "source": "real", "light": "ngay"},
                {"file": "c.mp4", "person_id": "P002", "source": "real", "light": "ham"},
            ],
            "chia_tap": {"syn_0001.png": "test", "a.mp4": "train", "b.mp4": "test", "c.mp4": "test"},
            "nguoi": {"P001": {"phu_kien": "khong"}, "P002": {"phu_kien": "kinh"}},
            "muc_tieu": {"muc_tieu_moi_o": 2, "hang": ["khong", "kinh"], "cot": ["ngay", "ham"]},
        }
        with patch.object(qc, "FLAGS", []):
            qc.todo2_hoso_chia_tap_ma_tran(lot)
            got = {(f["doi_tuong"], f["vi_tri"], f["quy_tac"]) for f in qc.FLAGS}
        self.assertEqual(got, {
            ("syn_0001.png", "split", "synth_trong_test"),
            ("P001", "split", "ro_ri_nguoi"),
            ("ma_tran", "khong|ham", "o_thieu"),
            ("ma_tran", "kinh|ngay", "o_thieu"),
            ("ma_tran", "kinh|ham", "o_thieu"),
        })

    def test_danh_tinh_co_ban_va_nang_cao(self):
        lot = {
            "manifest": [
                {"file": "cab_2019.mp4", "ghi_chu": "GPS tắt khi thu"},
                {"file": "Nguyen_Van_An_ngap.mp4", "ghi_chu": ""},
                {"file": "tran.thi.binh_dms03.mp4", "ghi_chu": ""},
                {"file": "cab_2252.mp4", "ghi_chu": "GPS 21.0285,105.8542 bãi thử"},
                {"file": "cab_2078.mp4", "ghi_chu": "bãi thử 21.0131, 105.7768"},
                {"file": "cab_2276.mp4", "ghi_chu": "xe 30A-512.34, cửa trái"},
                {"file": "cab_2001.mp4", "ghi_chu": ""},
                {"file": "syn_0001.png", "ghi_chu": ""},
            ]
        }
        with patch.object(qc, "FLAGS", []):
            qc.hoso_danh_tinh_co_ban(lot)
            qc.tuychon_danh_tinh_nang_cao(lot)
            got = {(f["doi_tuong"], f["vi_tri"], f["quy_tac"]) for f in qc.FLAGS}
        self.assertEqual(got, {
            ("Nguyen_Van_An_ngap.mp4", "file", "danh_tinh_ten"),
            ("cab_2252.mp4", "ghi_chu", "danh_tinh_gps"),
            ("tran.thi.binh_dms03.mp4", "file", "danh_tinh_ten_nang_cao"),
            ("cab_2078.mp4", "ghi_chu", "danh_tinh_gps_nang_cao"),
            ("cab_2276.mp4", "ghi_chu", "danh_tinh_bien_so"),
        })


class OmsChecksTest(unittest.TestCase):
    def _pt(self, pid, x, y, occluded="0", outside="0", scope=""):
        return {
            "point": str(pid), "x": str(x) if x != "" else "", "y": str(y) if y != "" else "",
            "occluded": occluded, "outside": outside, "scope": scope,
        }

    def test_todo6_seatbelt_masks(self):
        lot = {
            "ten_lop": {1: "person", 4: "seatbelt"},
            "coco": {"images": [{"id": 1, "width": 200, "height": 200}]},
            "anh": {1: [
                {"id": 10, "category_id": 1, "bbox": [10, 10, 80, 120],
                 "attributes": {"seat": "S1", "age": "adult", "belt": "fastened"}},
                {"id": 11, "category_id": 1, "bbox": [100, 10, 80, 120],
                 "attributes": {"seat": "S2", "age": "adult", "belt": "fastened"}},
                {"id": 20, "category_id": 4, "bbox": [110, 20, 40, 80],
                 "segmentation": [[110, 20, 150, 20, 150, 100, 110, 100]],
                 "attributes": {"part": "diagonal", "seat": "S2"}},
                {"id": 21, "category_id": 4, "bbox": [110, 20, 40, 80],
                 "segmentation": [[115, 25, 145, 25, 145, 95, 115, 95]],
                 "attributes": {"part": "diagonal", "seat": "S2"}},
            ]},
            "pose": {
                10: {6: self._pt(6, 70, 30), 7: self._pt(7, 30, 30)},
                11: {6: self._pt(6, 170, 30), 7: self._pt(7, 110, 30), 10: self._pt(10, 130, 60)},
            },
        }
        with patch.object(qc, "FLAGS", []):
            qc.todo6_bai2_mat_na(lot)
            got = {(f["doi_tuong"], f["vi_tri"], f["quy_tac"]) for f in qc.FLAGS}
        self.assertIn(("1", "ann=10", "thieu_mat_na"), got)
        self.assertIn(("1", "ann=20;11", "mat_na_phu_tay"), got)
        self.assertIn(("1", "ann=20;21", "mat_na_trung"), got)

    def test_todo7_pose_checks_and_crossed_arms_valid(self):
        lot = {
            "ten_lop": {1: "person"},
            "anh": {1: [
                {"id": 1, "category_id": 1, "bbox": [0, 0, 10, 10], "attributes": {}},
                {"id": 2, "category_id": 1, "bbox": [0, 0, 10, 10], "attributes": {}},
                {"id": 3, "category_id": 1, "bbox": [0, 0, 10, 10], "attributes": {}},
                {"id": 4, "category_id": 1, "bbox": [0, 0, 10, 10], "attributes": {}},
            ]},
            "pose": {
                2: {
                    1: self._pt(1, 50, 20), 2: self._pt(2, 55, 18), 3: self._pt(3, 45, 18),
                    6: self._pt(6, 70, 40, occluded="1"), 7: self._pt(7, 30, 40, occluded="1"),
                    14: self._pt(14, 70, 90, occluded="1", outside="1"),
                },
                3: {
                    6: self._pt(6, 30, 40), 7: self._pt(7, 70, 40),
                    12: self._pt(12, 65, 80), 13: self._pt(13, 35, 80),
                    1: self._pt(1, 50, 20), 2: self._pt(2, 55, 18), 3: self._pt(3, 45, 18),
                },
                4: {
                    1: self._pt(1, 50, 20), 6: self._pt(6, 70, 40), 7: self._pt(7, 30, 40),
                    10: self._pt(10, 35, 60), 11: self._pt(11, 65, 60),
                    12: self._pt(12, 65, 80), 13: self._pt(13, 35, 80),
                },
            },
        }
        with patch.object(qc, "FLAGS", []):
            qc.todo7_bai4_pose(lot)
            got = {(f["vi_tri"], f["quy_tac"]) for f in qc.FLAGS}
        self.assertEqual(got, {
            ("ann=1", "thieu_pose"),
            ("ann=2", "pose_occ_out"),
            ("ann=2", "pose_thieu_scope"),
            ("ann=3", "pose_dao_lr"),
        })

    def test_tuychon_oms_nang_cao(self):
        lot = {
            "ten_lop": {1: "person", 2: "child_seat"},
            "vung_ghe": {"S3": [830, 120, 1100, 400], "S4": [530, 120, 750, 400]},
            "anh": {1: [
                {"id": 10, "category_id": 2, "bbox": [580, 150, 100, 150], "attributes": {"seat": "S4"}},
                {"id": 11, "category_id": 1, "bbox": [590, 170, 80, 120],
                 "attributes": {"seat": "S5", "age": "child", "belt": "fastened"}},
                {"id": 12, "category_id": 2, "bbox": [880, 150, 100, 150], "attributes": {"seat": "S3"}},
            ]},
            "pose": {
                11: {
                    6: self._pt(6, 650, 200, occluded="1"), 7: self._pt(7, 610, 200, occluded="1"),
                    12: self._pt(12, 645, 270), 13: self._pt(13, 615, 270),
                },
            },
        }
        with patch.object(qc, "FLAGS", []):
            qc.tuychon_oms_nang_cao(lot)
            got = {(f["vi_tri"], f["quy_tac"]) for f in qc.FLAGS}
        self.assertEqual(got, {
            ("ann=11", "seat_theo_hong"),
            ("ann=11", "belt_khong_can_cu"),
            ("ann=11;10", "ghe_tre_lech"),
            ("ann=12", "ghe_tre_khong_tre"),
        })


class DmsAndBai3ChecksTest(unittest.TestCase):
    def _eye_pts(self, clip, frame, mat, ear_val, x0=560.0, y0=330.0):
        """Tạo 8 điểm mắt có EAR gần bằng ear_val (2 khoé ngang cách 40px, 2 cặp đứng cách 40*ear_val)."""
        h = 40.0 * ear_val / 2.0
        base = 14 if mat == "mattrai" else 22
        coords = {
            base + 0: (x0, y0),
            base + 1: (x0 + 10, y0 - h),
            base + 2: (x0 + 20, y0 - h),
            base + 3: (x0 + 30, y0 - h),
            base + 4: (x0 + 40, y0),
            base + 5: (x0 + 30, y0 + h),
            base + 6: (x0 + 20, y0 + h),
            base + 7: (x0 + 10, y0 + h),
        }
        return [
            {"clip": clip, "frame": str(frame), "group": "F1", "skeleton": mat,
             "point_id": str(pid), "x": str(x), "y": str(y), "occluded": "0", "outside": "0"}
            for pid, (x, y) in coords.items()
        ]

    def _ear_lot(self, clip, n_frames, left_ears, right_ears, eyes=None, omit_frames=()):
        eyes = eyes or ["open"] * n_frames
        frames = [
            {"clip": clip, "frame": str(f), "face_x1": "500", "face_y1": "250",
             "face_x2": "750", "face_y2": "500", "eye": eyes[f], "mouth": "closed",
             "head": "front", "gaze": "road", "can_review": "0"}
            for f in range(n_frames)
        ]
        diem = {}
        for f in range(n_frames):
            if f in omit_frames:
                diem[(clip, f)] = []
            else:
                diem[(clip, f)] = (
                    self._eye_pts(clip, f, "mattrai", left_ears[f], x0=560.0)
                    + self._eye_pts(clip, f, "matphai", right_ears[f], x0=670.0)
                )
        return {"frames": {clip: frames}, "diem": diem}

    def test_todo3_dms_events_frames_values_and_overlap(self):
        frs = [
            {"clip": "c1", "frame": str(f), "eye": "open", "mouth": "closed", "head": "front", "gaze": "road"}
            for f in range(120)
        ]
        # Đoạn eye=closed 0..19 (20 frame) thiếu sự kiện
        for f in range(0, 20):
            frs[f]["eye"] = "closed"
        # Sự kiện yawn 30..69 (40 frame) nhưng mouth vẫn closed -> su_kien_vs_frame
        # Sự kiện phone gõ đảo 110..80 có frame gaze=phone 80..110 -> không được báo thiếu sự kiện
        for f in range(80, 111):
            frs[f]["gaze"] = "phone"
        # Giá trị gaze rỗng ở frame 25..26
        frs[25]["gaze"] = ""
        frs[26]["gaze"] = ""
        # Clip c2 có hai sự kiện eyes_closed chồng nhau (10-30 và 20-40)
        frs2 = [
            {"clip": "c2", "frame": str(f), "eye": "closed" if 10 <= f <= 35 else "open",
             "mouth": "closed", "head": "front", "gaze": "road"}
            for f in range(50)
        ]
        lot = {
            "frames": {"c1": frs, "c2": frs2},
            "events": {
                "c1": [
                    {"row": "2", "clip": "c1", "event": "yawn", "start": "30", "end": "69"},
                    {"row": "3", "clip": "c1", "event": "phone", "start": "110", "end": "80"},
                ],
                "c2": [
                    {"row": "4", "clip": "c2", "event": "eyes_closed", "start": "10", "end": "30"},
                    {"row": "5", "clip": "c2", "event": "eyes_closed", "start": "20", "end": "40"},
                ],
            },
        }
        with patch.object(qc, "FLAGS", []):
            qc.todo3_dms_su_kien_vs_frame(lot)
            got = {(f["doi_tuong"], f["vi_tri"], f["quy_tac"]) for f in qc.FLAGS}
        self.assertEqual(got, {
            ("c1", "30-69", "su_kien_vs_frame"),
            ("c1", "0-19", "frame_thieu_su_kien"),
            ("c1", "25-26", "gia_tri_khong_hop_le"),
            ("c2", "20-30", "chong_lan"),
        })

    def test_todo4_ear_5_sai_va_5_dung(self):
        # 5 ca SAI cố ý -> phải ra đủ 5 cờ
        sai_cases = [
            # S1: cả 2 mắt tụt EAR (0.05 so với mở 0.30) trong 6 frame (10-15)
            self._ear_lot("s1", 30,
                          [0.05 if 10 <= f <= 15 else 0.30 for f in range(30)],
                          [0.05 if 10 <= f <= 15 else 0.30 for f in range(30)]),
            # S2: chỉ mắt trái tụt EAR (lóa kính / lệch điểm) 8 frame (10-17)
            self._ear_lot("s2", 30,
                          [0.04 if 10 <= f <= 17 else 0.22 for f in range(30)],
                          [0.22 for _ in range(30)]),
            # S3: chỉ mắt phải tụt EAR 5 frame đúng ngưỡng biên (12-16)
            self._ear_lot("s3", 30,
                          [0.30 for _ in range(30)],
                          [0.10 if 12 <= f <= 16 else 0.30 for f in range(30)]),
            # S4: người đeo kính (mở ~0.20) nhưng tụt xuống 0.06 (< 0.09) trong 7 frame
            self._ear_lot("s4", 30,
                          [0.06 if 8 <= f <= 14 else 0.20 for f in range(30)],
                          [0.06 if 8 <= f <= 14 else 0.20 for f in range(30)]),
            # S5: đoạn ở sát cuối clip (25-29, đúng 5 frame)
            self._ear_lot("s5", 30,
                          [0.08 if 25 <= f <= 29 else 0.30 for f in range(30)],
                          [0.30 for _ in range(30)]),
        ]
        sai_flags = []
        for lot in sai_cases:
            with patch.object(qc, "FLAGS", []):
                qc.todo4_dms_ear(lot)
                sai_flags.extend(qc.FLAGS)
        self.assertEqual(len(sai_flags), 5)
        self.assertTrue(all(f["quy_tac"] == "ear_vs_nhan" for f in sai_flags))

        # 5 ca ĐÚNG -> phải ra 0 cờ
        dung_cases = [
            # D1: người đeo kính EAR lúc mở thấp ~0.21 cả clip
            self._ear_lot("d1", 30, [0.21] * 30, [0.21] * 30),
            # D2: chớp mắt ngắn chỉ 4 frame (< 5 frame)
            self._ear_lot("d2", 30,
                          [0.05 if 10 <= f <= 13 else 0.30 for f in range(30)],
                          [0.05 if 10 <= f <= 13 else 0.30 for f in range(30)]),
            # D3: mắt nhắm thật 10 frame nhưng nhãn đã đúng eye=closed
            self._ear_lot("d3", 30,
                          [0.05 if 10 <= f <= 19 else 0.30 for f in range(30)],
                          [0.05 if 10 <= f <= 19 else 0.30 for f in range(30)],
                          eyes=["closed" if 10 <= f <= 19 else "open" for f in range(30)]),
            # D4: mắt bị che 10 frame, nhãn eye=occluded
            self._ear_lot("d4", 30,
                          [0.05 if 10 <= f <= 19 else 0.30 for f in range(30)],
                          [0.05 if 10 <= f <= 19 else 0.30 for f in range(30)],
                          eyes=["occluded" if 10 <= f <= 19 else "open" for f in range(30)]),
            # D5: thiếu điểm mắt (outside=1 / không có tọa độ) trong 10 frame
            self._ear_lot("d5", 30, [0.30] * 30, [0.30] * 30, omit_frames=set(range(10, 20))),
        ]
        dung_flags = []
        for lot in dung_cases:
            with patch.object(qc, "FLAGS", []):
                qc.todo4_dms_ear(lot)
                dung_flags.extend(qc.FLAGS)
        self.assertEqual(len(dung_flags), 0)

    def test_todo5_bai3_and_bonus_vi_tri(self):
        # Tạo khung 3 frame sạch cho clip c1 (camera guong), chèn lỗi có chủ đích
        def make_clean_frame(clip, f, dx=0.0):
            rows = []
            centers = {
                "longmaytrai": (560 + dx, 290), "longmayphai": (700 + dx, 290),
                "songmui": (630 + dx, 355), "mattrai": (575 + dx, 330),
                "matphai": (690 + dx, 330), "moingoai": (630 + dx, 435), "moitrong": (630 + dx, 435),
            }
            for sk, ps in qc.SKELETON.items():
                cx, cy = centers[sk]
                for idx, pid in enumerate(ps):
                    rows.append({
                        "clip": clip, "frame": str(f), "group": "F1", "skeleton": sk,
                        "point_id": str(pid), "x": str(cx + idx * 1.5), "y": str(cy),
                        "occluded": "0", "outside": "0",
                    })
            return rows

        frs = [
            {"clip": "c1", "frame": str(f), "face_x1": "500", "face_y1": "250",
             "face_x2": "750", "face_y2": "500", "eye": "open", "mouth": "closed",
             "head": "front", "gaze": "road"}
            for f in range(4)
        ]
        f0 = make_clean_frame("c1", 0)
        # f1: trùng point_id + occ_va_out + 1 điểm ngoài hộp (không gây nhảy cả skeleton)
        f1 = make_clean_frame("c1", 1)
        f1[0]["point_id"] = f1[1]["point_id"]
        f1[10]["occluded"] = "1"
        f1[10]["outside"] = "1"
        f1[12]["x"] = "800.0"
        # f2: cả skeleton mattrai nhảy 45px (> 10% của 250px)
        f2 = make_clean_frame("c1", 2)
        for p in f2:
            if p["skeleton"] == "mattrai":
                p["x"] = str(float(p["x"]) + 45.0)
        # f3: quay lại bình thường nhưng thiếu hẳn longmayphai
        f3 = [p for p in make_clean_frame("c1", 3) if p["skeleton"] != "longmayphai"]

        lot = {
            "manifest": [{"file": "c1.mp4", "camera": "guong", "scenario": "DMS-05"}],
            "frames": {"c1": frs},
            "diem": {("c1", 0): f0, ("c1", 1): f1, ("c1", 2): f2, ("c1", 3): f3},
        }
        with patch.object(qc, "FLAGS", []):
            qc.todo5_bai3_cau_truc(lot)
            qc.tuychon_bai3_vi_tri(lot)
            got = {(f["vi_tri"], f["quy_tac"]) for f in qc.FLAGS}
        self.assertEqual(got, {
            ("1-1", "trung_point_id"),
            ("1-1", "occ_va_out"),
            ("1-1", "diem_ngoai_hop"),
            ("2-2", "nhay_diem"),
            ("3-3", "thieu_skeleton"),
        })


if __name__ == "__main__":
    unittest.main()
