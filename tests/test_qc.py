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


if __name__ == "__main__":
    unittest.main()
