"""kiem_cabin.py — script QC lô cabin, Day 23 · GĐ2 (bản học viên).

Chạy:   python src/kiem_cabin.py lo/CAB-B01 --out report.csv
Chấm thử trên lô luyện:  python src/kiem_cabin.py luyen/CAB-L01 --out r.csv
                         python src/cham_report.py r.csv luyen/dap_an_CAB-L01.csv

Mỗi dòng report là MỘT CÂU HỎI cho người kiểm, chưa phải kết luận (Day 21).
Cột report: phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet
  phan      : hoso | dms | oms
  doi_tuong : hoso -> tên file / consent_id / person_id / "ma_tran"
              dms  -> mã clip        oms -> image_id
  vi_tri    : dms  -> "start-end" (frame, tính cả hai đầu), để trống nếu cấp clip
              oms  -> "ann=<id>[;<id>...]"
              hoso -> tên cột liên quan: file | ghi_chu | consent_id | split; ô ma trận: "<phu_kien>|<light>"
  muc       : cao | tb | thap

Đã có sẵn (lấy từ script trong video Day 21, 22, 23):
  hoso_danh_tinh_co_ban, hoso_thieu_phieu_co_ban, dms_bang_su_kien, oms_bai1_co_ban
Phần TODO-1 … TODO-7 là phần bắt buộc của Lab. Phần TUỲ CHỌN (+) có điểm cộng.
Được nhờ trợ lý AI viết code, nhưng: quy tắc lấy từ guideline, không để AI đoán;
chạy thử trên dòng sai cố ý và dòng đúng trước khi tin; không dán ảnh mặt vào AI.
"""
import argparse, csv, json, math, os, re, statistics
from collections import Counter, defaultdict

from cabin_chuan import (GIA_TRI, SU_KIEN, SO_FRAME_TOI_THIEU, SKELETON, EAR_DIEM, GHE,
                         THUOC_TINH_PERSON, CAP_POSE, MOC_DAU, NGUONG_POSE_VISIBLE,
                         doc_csv, ear_mat, mar, runs, doc_coco)

FLAGS = []
def flag(phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet):
    FLAGS.append(dict(phan=phan, doi_tuong=str(doi_tuong), vi_tri=vi_tri, quy_tac=quy_tac,
                      muc=muc, bai=bai, chi_tiet=chi_tiet))

def gop_frame(frames, gap=1):
    """[3,4,5,9,10] -> [[3,5],[9,10]]: gộp frame liền nhau để báo theo đoạn."""
    out = []
    for f in sorted(set(frames)):
        if out and f - out[-1][1] <= gap: out[-1][1] = f
        else: out.append([f, f])
    return out

# =====================================================================
# Nạp lô — đã viết sẵn, không cần sửa
# =====================================================================
def nap_lo(lo):
    L = {}
    hd, dd, od = (os.path.join(lo, x) for x in ("hoso", "dms", "oms"))
    L["manifest"] = doc_csv(os.path.join(hd, "manifest.csv"))
    L["nguoi"] = {r["person_id"]: r for r in doc_csv(os.path.join(hd, "nguoi_tham_gia.csv"))}
    L["phieu"] = {r["consent_id"]: r for r in doc_csv(os.path.join(hd, "phieu_dong_y.csv"))}
    L["chia_tap"] = {r["file"]: r["split"] for r in doc_csv(os.path.join(hd, "chia_tap.csv"))}
    L["kich_ban"] = {r["scenario"]: r for r in doc_csv(os.path.join(hd, "kich_ban.csv"))}
    L["muc_tieu"] = json.load(open(os.path.join(hd, "muc_tieu.json"), encoding="utf-8"))
    # DMS
    L["frames"] = defaultdict(list)                    # clip -> list dòng frames.csv (đã sắp theo frame)
    for r in doc_csv(os.path.join(dd, "frames.csv")):
        L["frames"][r["clip"]].append(r)
    for c in L["frames"]:
        L["frames"][c].sort(key=lambda r: int(r["frame"]))
    L["events"] = defaultdict(list)                    # clip -> list dòng events.csv
    for r in doc_csv(os.path.join(dd, "events.csv")):
        L["events"][r["clip"]].append(r)
    L["diem"] = defaultdict(list)                      # (clip, frame) -> list dòng face_points.csv
    with open(os.path.join(dd, "face_points.csv"), newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            L["diem"][(r["clip"], int(r["frame"]))].append(r)
    # OMS
    L["coco"], L["ten_lop"] = doc_coco(os.path.join(od, "instances_default.json"))
    L["anh"] = defaultdict(list)                       # image_id -> list annotation
    for a in L["coco"]["annotations"]:
        L["anh"][a["image_id"]].append(a)
    L["pose"] = defaultdict(dict)                      # person_ann_id -> {point: dòng pose_points.csv}
    for r in doc_csv(os.path.join(od, "pose_points.csv")):
        L["pose"][int(r["person_ann_id"])][int(r["point"])] = r
    L["vung_ghe"] = json.load(open(os.path.join(od, "so_do_ghe.json"), encoding="utf-8"))["vung"]
    return L

def diem_dung_duoc(L, clip, frame):
    """dict point_id -> (x, y) cho các điểm có toạ độ và không Outside."""
    return {int(p["point_id"]): (float(p["x"]), float(p["y"]))
            for p in L["diem"][(clip, frame)] if p["x"] != "" and p["outside"] == "0"}

# =====================================================================
# ĐÃ CÓ SẴN — bản cơ bản theo video
# =====================================================================
def hoso_danh_tinh_co_ban(L):
    """Video Day 23 · chặng 2: bắt tên dạng Ho_Ten và GPS kèm toạ độ (tránh cờ nhầm 'GPS tắt')."""
    mau_ten = re.compile(r"[A-Z][a-z]+_[A-Z][a-z]+")
    mau_gps = re.compile(r"gps", re.I)
    mau_toa_do = re.compile(r"-?\d+\.\d+\s*,\s*-?\d+\.\d+")
    for r in L["manifest"]:
        if mau_ten.search(r["file"]):
            flag("hoso", r["file"], "file", "danh_tinh_ten", "cao", "Ô 2",
                 f"nghi tên thật trong tên file: {r['file']}")
        if mau_gps.search(r["ghi_chu"]) and mau_toa_do.search(r["ghi_chu"]):
            flag("hoso", r["file"], "ghi_chu", "danh_tinh_gps", "cao", "Ô 2",
                 f"toạ độ GPS trong ghi chú: {r['ghi_chu']}")

def hoso_thieu_phieu_co_ban(L):
    """Video: ai chưa có mã phiếu thì in THIEU PHIEU. (Bản này còn ngây thơ — xem TODO-1.)"""
    for r in L["manifest"]:
        if not r["consent_id"]:
            flag("hoso", r["file"], "consent_id", "thieu_phieu", "cao", "Ô 2", "THIEU PHIEU")

def dms_bang_su_kien(L):
    """Video Day 21 · chặng 5: check_events.py (đã sửa: nhắm mắt <= 15 frame là quá ngắn)."""
    for clip, evs in L["events"].items():
        for e in evs:
            s, t, ten = int(e["start"]), int(e["end"]), e["event"]
            if t < s:
                flag("dms", clip, f"{t}-{s}", "end_nho_hon_start", "cao", "DMS", f"dòng {e['row']}: end < start")
                continue
            if t - s + 1 < SO_FRAME_TOI_THIEU.get(ten, 1):
                flag("dms", clip, f"{s}-{t}", "su_kien_qua_ngan", "cao", "DMS", f"dòng {e['row']}: {ten} {t-s+1} frame")

def oms_bai1_co_ban(L):
    """Video Day 22 (kiem_oms.py) + Day 23 (check_oms.py đã sửa: chỉ đếm person, trừ 1 người lớn + 1 trẻ)."""
    ten = L["ten_lop"]
    for img, anns in L["anh"].items():
        ghe = defaultdict(list)
        for a in anns:
            if ten[a["category_id"]] != "person":
                continue
            at = a.get("attributes", {})
            thieu = [k for k in ("seat", "age", "belt") if not at.get(k)]
            if thieu:
                flag("oms", img, f"ann={a['id']}", "thieu_thuoc_tinh", "cao", "Bài 1", "THIEU " + ",".join(thieu))
            if at.get("age") == "child" and at.get("seat") == "S1":
                flag("oms", img, f"ann={a['id']}", "tre_ghe_lai", "cao", "Bài 1", "TRE O GHE LAI")
            if at.get("seat"):
                ghe[at["seat"]].append(a)
        for s, ps in ghe.items():
            tuoi = [p.get("attributes", {}).get("age") or "chua_gan" for p in ps]
            if len(ps) > 1 and not (len(ps) == 2 and {"adult", "child"} == set(tuoi)):
                flag("oms", img, "ann=" + ";".join(str(p["id"]) for p in ps), "trung_ghe", "cao", "Bài 1", f"ghế {s}: {tuoi}")

# =====================================================================
# TODO — BẮT BUỘC
# =====================================================================
def todo1_hoso_phieu(L):
    """TODO-1 (Ô 2). Thay hoso_thieu_phieu_co_ban bằng kiểm phiếu thật sự:
    - chỉ clip source=real mới cần phiếu (synthetic không có người thật);
    - consent_id phải có trong phieu_dong_y.csv và đúng person_id của clip;
    - phiếu hợp lệ: đủ 6 ô tick (muc_dich, du_lieu, thoi_han, rut_lai, lien_he, don_vi),
      nguoi_tick = nguoi_tham_gia (tự nguyện), trang_thai khác da_rut.
    Gợi ý: báo theo từng file của manifest, doi_tuong = tên file.
    """
    muc_tick = ("muc_dich", "du_lieu", "thoi_han", "rut_lai", "lien_he", "don_vi")
    for r in L["manifest"]:
        if r["source"] != "real":
            continue
        cid = r["consent_id"]
        if not cid:
            flag("hoso", r["file"], "consent_id", "thieu_phieu", "cao", "Ô 2",
                 f"clip thật ({r['person_id']}) thiếu consent_id")
            continue
        p = L["phieu"].get(cid)
        if p is None:
            flag("hoso", r["file"], "consent_id", "phieu_khong_ton_tai", "cao", "Ô 2",
                 f"không tìm thấy phiếu {cid} trong phieu_dong_y.csv")
            continue
        if p["person_id"] != r["person_id"]:
            flag("hoso", r["file"], "consent_id", "phieu_sai_nguoi", "cao", "Ô 2",
                 f"phiếu {cid} thuộc {p['person_id']} nhưng manifest ghi {r['person_id']}")
        ly_do = []
        if p["trang_thai"] == "da_rut":
            ly_do.append("đã rút đồng ý")
        thieu_muc = [c for c in muc_tick if p[c] != "1"]
        if thieu_muc:
            ly_do.append("thiếu tick " + ",".join(thieu_muc))
        if p["nguoi_tick"] != "nguoi_tham_gia":
            ly_do.append(f"nguoi_tick={p['nguoi_tick']}")
        if ly_do:
            flag("hoso", r["file"], "consent_id", "phieu_khong_hop_le", "cao", "Ô 2",
                 f"phiếu {cid} không hợp lệ: {'; '.join(ly_do)}")

def todo2_hoso_chia_tap_ma_tran(L):
    """TODO-2 (Ô 1, Ô 3).
    a) chia_tap.csv: synthetic không được nằm ở test; một person_id không được có clip ở cả train và test
       (báo doi_tuong = person_id).
    b) Ma trận phủ: đếm clip THẬT theo (phu_kien của người, light). Phụ kiện lấy từ nguoi_tham_gia.csv
       qua person_id. Ô nào < muc_tieu.json["muc_tieu_moi_o"] -> flag("hoso", "ma_tran", "kinh|ham", "o_thieu", ...).
    """
    tap_nguoi = defaultdict(set)
    dem = Counter()
    for r in L["manifest"]:
        sp = L["chia_tap"].get(r["file"])
        if r["source"] == "synth" and sp == "test":
            flag("hoso", r["file"], "split", "synth_trong_test", "cao", "Ô 3",
                 f"dữ liệu synthetic {r['file']} nằm trong tập test")
        if sp:
            tap_nguoi[r["person_id"]].add(sp)
        if r["source"] == "real":
            pk = L["nguoi"][r["person_id"]]["phu_kien"]
            dem[(pk, r["light"])] += 1
    for pid, splits in sorted(tap_nguoi.items()):
        if len(splits) > 1:
            flag("hoso", pid, "split", "ro_ri_nguoi", "cao", "Ô 3",
                 f"{pid} xuất hiện ở nhiều tập: {', '.join(sorted(splits))}")
    mt = L["muc_tieu"]
    muc_tieu = mt["muc_tieu_moi_o"]
    for pk in mt["hang"]:
        for light in mt["cot"]:
            so = dem[(pk, light)]
            if so < muc_tieu:
                flag("hoso", "ma_tran", f"{pk}|{light}", "o_thieu", "tb", "Ô 1",
                     f"ô {pk} × {light}: {so} clip thật < mục tiêu {muc_tieu}")

def todo3_dms_su_kien_vs_frame(L):
    """TODO-3 (DMS). Đối chiếu hai chiều giữa events.csv và nhãn từng frame:
    a) trong một sự kiện eyes_closed không được có frame eye=open; sự kiện yawn/phone phải có
       ít nhất một nửa số frame mouth=yawn / gaze=phone;
    b) đoạn eye=closed liên tục >= 16 frame, mouth=yawn >= 30, gaze=phone >= 30 mà không có
       sự kiện cùng loại phủ ít nhất một nửa -> thiếu sự kiện.
    Hàm runs() trong cabin_chuan trả về các đoạn liên tiếp.
    Sau giờ thực hành, bổ sung nhãn frame ngoài GIA_TRI và hai sự kiện cùng loại chồng nhau.
    Dùng các mã quy tắc trong bảng mã QC để report được chấm đúng loại lỗi.
    """
    pass

def todo4_dms_ear(L):
    """TODO-4 (DMS × Bài 3). EAR đối chiếu nhãn eye — NGƯỠNG THEO TỪNG CLIP.
    - EAR mỗi mắt: ear_mat(diem, "mattrai") / ear_mat(diem, "matphai") (6 trên 8 điểm, xem cabin_chuan).
    - Mức "mắt mở" của clip = trung vị EAR ở các frame eye=open của chính clip đó.
    - Cờ đoạn >= 5 frame: eye=open mà EAR < 45% mức mở (mỗi mắt xét riêng).
    Đừng dùng một ngưỡng chung 0,2 cho mọi người: thử rồi xem clip đeo kính trong lô luyện.
    Mỗi cờ là câu hỏi: nhãn sai (mắt nhắm thật) hay điểm Bài 3 sai (lóa kính)? -> mở video.
    """
    pass

def todo5_bai3_cau_truc(L):
    """TODO-5 (Bài 3, Facial Landmark 50). Với mỗi (clip, frame):
    - Point ID lặp trong group; skeleton thiếu hẳn (mọi điểm của skeleton không có dòng nào);
    - điểm vừa occluded=1 vừa outside=1;
    - trái/phải THEO ẢNH: trung bình x của mattrai (14–21) phải nhỏ hơn matphai (22–29);
      longmaytrai (0–4) nhỏ hơn longmayphai (5–9).
    Gộp các frame liền nhau bằng gop_frame() để báo theo đoạn.
    """
    pass

def _la_visible(row):
    """Điểm pose/landmark hợp lệ và nhìn thấy được (không occluded, không outside)."""
    return bool(row and row["x"] != "" and row["occluded"] == "0" and row["outside"] == "0")


def _kich_thuoc_anh_oms(L):
    """Map image_id -> (width, height) từ COCO metadata."""
    return {im["id"]: (int(im["width"]), int(im["height"])) for im in L["coco"].get("images", [])}


def _mat_na_nhi_phan(ann, width, height):
    """Vẽ tất cả polygon segmentation của annotation seatbelt ra mảng boolean (H, W)."""
    import numpy as np
    from PIL import Image, ImageDraw

    mask = Image.new("1", (width, height), 0)
    draw = ImageDraw.Draw(mask)
    for poly in ann.get("segmentation", []):
        pts = [(poly[i], poly[i + 1]) for i in range(0, len(poly) - 1, 2)]
        if len(pts) >= 3:
            draw.polygon(pts, fill=1)
    return np.asarray(mask, dtype=bool)


def _hai_vai_bi_che(L, person_id):
    """True nếu person có pose nhưng cả hai vai (6, 7) đều không Visible."""
    pm = L["pose"].get(person_id)
    if not pm:
        return False
    return not _la_visible(pm.get(6)) and not _la_visible(pm.get(7))


def _co_mat_na_trong_box(person_ann, diag_masks):
    """True nếu có mặt nạ dây chéo nằm trong vùng bbox của person (trường hợp sai nhãn seat)."""
    px, py, pw, ph = person_ann["bbox"]
    x2, y2 = px + pw, py + ph
    for b, _ in diag_masks:
        bx, by, bw, bh = b["bbox"]
        cx, cy = bx + bw / 2, by + bh / 2
        if px <= cx <= x2 and py <= cy <= y2:
            return True
    return False


def todo6_bai2_mat_na(L):
    """TODO-6 (Bài 2, mặt nạ dây an toàn; category 'seatbelt', attributes part/seat).
    - person belt=fastened mà ghế đó không có mặt nạ part=diagonal;
    - cổ tay (pose 10, 11) Visible nằm trong mặt nạ dây chéo -> mặt nạ phủ tay (chỉ tô pixel nhìn thấy);
    - hai mặt nạ trùng nhau > 30% diện tích mặt nạ nhỏ hơn.
    """
    ten = L["ten_lop"]
    sizes = _kich_thuoc_anh_oms(L)
    for img, anns in L["anh"].items():
        w, h = sizes.get(img, (1280, 800))
        persons = [a for a in anns if ten[a["category_id"]] == "person"]
        belts = [a for a in anns if ten[a["category_id"]] == "seatbelt"]
        belt_masks = [(b, _mat_na_nhi_phan(b, w, h)) for b in belts]
        diag_masks = [(b, m) for b, m in belt_masks if b.get("attributes", {}).get("part") == "diagonal"]
        diag_seats = {b.get("attributes", {}).get("seat") for b, _ in diag_masks}

        for p in persons:
            at = p.get("attributes", {})
            p_seat = at.get("seat")
            if at.get("belt") == "fastened" and p_seat not in diag_seats:
                if not _hai_vai_bi_che(L, p["id"]) and not _co_mat_na_trong_box(p, diag_masks):
                    flag("oms", img, f"ann={p['id']}", "thieu_mat_na", "cao", "Bài 2",
                         f"ghế {p_seat or '?'} belt=fastened nhưng thiếu mặt nạ diagonal")

            pm = L["pose"].get(p["id"], {})
            for b, m in diag_masks:
                hits = []
                for wp in (10, 11):
                    r = pm.get(wp)
                    if not _la_visible(r):
                        continue
                    px, py = int(round(float(r["x"]))), int(round(float(r["y"])))
                    if 0 <= px < w and 0 <= py < h and m[py, px]:
                        hits.append(str(wp))
                if hits:
                    flag("oms", img, f"ann={b['id']};{p['id']}", "mat_na_phu_tay", "cao", "Bài 2",
                         f"mặt nạ dây chéo #{b['id']} phủ cổ tay pose {','.join(hits)} của #{p['id']}")

        for i in range(len(belt_masks)):
            b1, m1 = belt_masks[i]
            a1 = int(m1.sum())
            if a1 == 0:
                continue
            for j in range(i + 1, len(belt_masks)):
                b2, m2 = belt_masks[j]
                a2 = int(m2.sum())
                nho = min(a1, a2)
                if nho == 0:
                    continue
                inter = int((m1 & m2).sum())
                if inter / nho > 0.30:
                    flag("oms", img, f"ann={b1['id']};{b2['id']}", "mat_na_trung", "cao", "Bài 2",
                         f"hai mặt nạ #{b1['id']} và #{b2['id']} trùng {inter / nho:.0%} diện tích mặt nạ nhỏ hơn")


def todo7_bai4_pose(L):
    """TODO-7 (Bài 4, pose 17 điểm, L = trái ảnh = số lẻ).
    - person không có skeleton nào;
    - điểm vừa occluded=1 vừa outside=1;
    - dưới 6 điểm Visible mà scope khác UNCERTAIN_SCOPE (khi còn mốc đầu 1–5);
    - L/R theo ảnh: x(7) < x(6) và x(13) < x(12). KHÔNG kiểm cổ tay: khoanh tay là hợp lệ.
    """
    ten = L["ten_lop"]
    for img, anns in L["anh"].items():
        for p in anns:
            if ten[p["category_id"]] != "person":
                continue
            pid = p["id"]
            pm = L["pose"].get(pid)
            if not pm or not any(r["x"] != "" for r in pm.values()):
                flag("oms", img, f"ann={pid}", "thieu_pose", "cao", "Bài 4",
                     f"person #{pid} không có pose skeleton")
                continue

            occ_out = [str(pt) for pt, r in sorted(pm.items()) if r["occluded"] == "1" and r["outside"] == "1"]
            if occ_out:
                flag("oms", img, f"ann={pid}", "pose_occ_out", "cao", "Bài 4",
                     f"điểm pose {', '.join(occ_out)} vừa occluded=1 vừa outside=1")

            n_vis = sum(1 for r in pm.values() if _la_visible(r))
            has_head = any(pt in pm and pm[pt]["x"] != "" and pm[pt]["outside"] == "0" for pt in MOC_DAU)
            has_uncertain = any(r.get("scope") == "UNCERTAIN_SCOPE" for r in pm.values())
            if n_vis < NGUONG_POSE_VISIBLE and has_head and not has_uncertain:
                flag("oms", img, f"ann={pid}", "pose_thieu_scope", "cao", "Bài 4",
                     f"chỉ {n_vis}/17 điểm Visible (còn mốc đầu 1–5) nhưng thiếu UNCERTAIN_SCOPE")

            dao = []
            for l_pt, r_pt, ten_cap in ((7, 6, "vai (7,6)"), (13, 12, "háng (13,12)")):
                rl, rr = pm.get(l_pt), pm.get(r_pt)
                if rl and rr and rl["x"] != "" and rr["x"] != "" and rl["outside"] == "0" and rr["outside"] == "0":
                    if float(rl["x"]) >= float(rr["x"]):
                        dao.append(ten_cap)
            if dao:
                flag("oms", img, f"ann={pid}", "pose_dao_lr", "cao", "Bài 4",
                     f"đảo trái/phải theo ảnh tại {', '.join(dao)}")

# =====================================================================
# TUỲ CHỌN (+)
# =====================================================================
def tuychon_danh_tinh_nang_cao(L):
    """(+) Bắt cả 'tran.thi.binh_...' (họ phổ biến, chữ thường), toạ độ không có chữ GPS,
    biển số kiểu 30A-512.34. Và đừng cờ 'GPS tắt' — không có toạ độ thì không lộ vị trí."""
    ho_pho_bien = "nguyen|tran|le|pham|hoang|huynh|phan|vu|vo|dang|bui|do|ho|ngo|duong|ly"
    mau_ten_thuong = re.compile(rf"(?:^|[._-])({ho_pho_bien})[._][a-z]+(?:[._][a-z]+)+")
    mau_gps = re.compile(r"gps", re.I)
    mau_toa_do = re.compile(r"-?\d{1,3}\.\d+\s*,\s*-?\d{1,3}\.\d+")
    mau_bien_so = re.compile(r"\b\d{2}[A-Z]{1,2}-\d{3,5}(?:\.\d{2})?\b")
    for r in L["manifest"]:
        stem = os.path.splitext(r["file"])[0]
        if mau_ten_thuong.search(stem):
            flag("hoso", r["file"], "file", "danh_tinh_ten_nang_cao", "cao", "Ô 2+",
                 f"nghi tên thật viết thường trong tên file: {r['file']}")
        ghi_chu = r["ghi_chu"]
        if mau_toa_do.search(ghi_chu) and not mau_gps.search(ghi_chu):
            flag("hoso", r["file"], "ghi_chu", "danh_tinh_gps_nang_cao", "cao", "Ô 2+",
                 f"toạ độ trong ghi chú không kèm chữ GPS: {ghi_chu}")
        if mau_bien_so.search(ghi_chu):
            flag("hoso", r["file"], "ghi_chu", "danh_tinh_bien_so", "cao", "Ô 2+",
                 f"biển số xe trong ghi chú: {ghi_chu}")

def tuychon_dms_mar_kich_ban(L):
    """(+) MAR (môi trong 42/46, 44/48) cao >= 10 frame mà mouth không phải yawn; số sự kiện
    theo kich_ban.csv (cột su_kien_ky_vong) khác số sự kiện đã gán -> cờ cấp clip (vi_tri trống)."""
    pass

def tuychon_oms_nang_cao(L):
    """(+) seat theo hông (trung điểm pose 12–13 nằm trong vùng ghế nào, so_do_ghe.json);
    belt=fastened mà hai vai không Visible; person nằm trong box child_seat nhưng khác seat;
    child_seat không có trẻ -> ứng viên 'ghế trống hay thiếu nhãn trẻ' (mức thấp, phải mở ảnh)."""
    ten = L["ten_lop"]
    vung = L.get("vung_ghe", {})
    for img, anns in L["anh"].items():
        persons = [a for a in anns if ten[a["category_id"]] == "person"]
        cseats = [a for a in anns if ten[a["category_id"]] == "child_seat"]

        for p in persons:
            at = p.get("attributes", {})
            p_seat = at.get("seat")
            pm = L["pose"].get(p["id"], {})
            r12, r13 = pm.get(12), pm.get(13)
            if r12 and r13 and r12["x"] != "" and r13["x"] != "" and r12["outside"] == "0" and r13["outside"] == "0":
                hx = (float(r12["x"]) + float(r13["x"])) / 2
                hy = (float(r12["y"]) + float(r13["y"])) / 2
                ghe_hong = [s for s, (x1, y1, x2, y2) in vung.items() if x1 <= hx <= x2 and y1 <= hy <= y2]
                if ghe_hong and p_seat not in ghe_hong:
                    flag("oms", img, f"ann={p['id']}", "seat_theo_hong", "tb", "Bài 1×4+",
                         f"trung điểm hông ({hx:.1f},{hy:.1f}) thuộc vùng {ghe_hong[0]} nhưng gán seat={p_seat or '?'}")
            if at.get("belt") == "fastened" and _hai_vai_bi_che(L, p["id"]):
                flag("oms", img, f"ann={p['id']}", "belt_khong_can_cu", "tb", "Bài 1+",
                     "belt=fastened nhưng cả hai vai (pose 6, 7) đều không Visible")

        for cs in cseats:
            cx, cy, cw, ch = cs["bbox"]
            cs_seat = cs.get("attributes", {}).get("seat")
            co_tre_cung_ghe = any(
                p.get("attributes", {}).get("age") == "child" and p.get("attributes", {}).get("seat") == cs_seat
                for p in persons
            )
            co_nguoi_trong_box = False
            for p in persons:
                px, py, pw, ph = p["bbox"]
                pcx, pcy = px + pw / 2, py + ph / 2
                if cx <= pcx <= cx + cw and cy <= pcy <= cy + ch:
                    co_nguoi_trong_box = True
                    p_seat = p.get("attributes", {}).get("seat")
                    if p_seat != cs_seat:
                        flag("oms", img, f"ann={p['id']};{cs['id']}", "ghe_tre_lech", "tb", "Bài 1+",
                             f"person #{p['id']} nằm trong child_seat #{cs['id']} ({cs_seat}) nhưng gán seat={p_seat or '?'}")
            if not co_tre_cung_ghe and not co_nguoi_trong_box:
                flag("oms", img, f"ann={cs['id']}", "ghe_tre_khong_tre", "thap", "Bài 1+",
                     f"child_seat #{cs['id']} ({cs_seat or '?'}) không có person age=child cùng seat — cần mở ảnh kiểm tra ghế trống hay thiếu nhãn trẻ")

def tuychon_bai3_vi_tri(L):
    """(+) điểm ngoài hộp mặt; skeleton nhảy > 10% bề rộng mặt giữa hai frame;
    thứ tự dọc mắt < mũi < miệng (mức thấp: mặt ngửa với camera táp-lô là hợp lệ)."""
    pass

# =====================================================================
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("lo"); ap.add_argument("--out", default="report.csv")
    a = ap.parse_args()
    L = nap_lo(a.lo)
    for fn in (hoso_danh_tinh_co_ban, dms_bang_su_kien, oms_bai1_co_ban,
               todo1_hoso_phieu, todo2_hoso_chia_tap_ma_tran, todo3_dms_su_kien_vs_frame, todo4_dms_ear,
               todo5_bai3_cau_truc, todo6_bai2_mat_na, todo7_bai4_pose,
               tuychon_danh_tinh_nang_cao, tuychon_dms_mar_kich_ban, tuychon_oms_nang_cao, tuychon_bai3_vi_tri):
        fn(L)
    with open(a.out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["phan", "doi_tuong", "vi_tri", "quy_tac", "muc", "bai", "chi_tiet"])
        w.writeheader(); w.writerows(FLAGS)
    c = Counter((x["phan"], x["quy_tac"]) for x in FLAGS)
    print(f"{len(FLAGS)} cờ -> {a.out}")
    for (p, q), n in sorted(c.items()):
        print(f"  {p:5s} {q:22s} {n}")

if __name__ == "__main__":
    main()
