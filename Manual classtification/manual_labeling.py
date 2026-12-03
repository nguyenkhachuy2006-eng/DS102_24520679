"""
CÔNG CỤ PHÂN LOẠI THỦ CÔNG NHÃN REVIEW TRONG TERMINAL
Dành cho đồ án DS102 (ViSpamReviews v2)
Chạy bằng lệnh:
    python manual_labeling.py
"""

import os
import sys
import pandas as pd

# Thiết lập UTF-8 cho console Windows để không bị lỗi font tiếng Việt
if sys.platform.startswith('win'):
    try:
        sys.stdout.reconfigure(encoding='utf-8')
        sys.stdin.reconfigure(encoding='utf-8')
    except AttributeError:
        pass

def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')

def find_file(filename, fallback_dirs):
    if os.path.exists(filename):
        return filename
    for d in fallback_dirs:
        candidate = os.path.join(d, filename)
        if os.path.exists(candidate):
            return candidate
    return None

def print_banner():
    print("=" * 85)
    print("           🎯 CÔNG CỤ PHÂN LOẠI THỦ CÔNG NHÃN REVIEW (TERMINAL CLI)")
    print("=" * 85)
    print("📌 BẢNG QUY TẮC NHẬN DIỆN 4 NHÃN (ViSpamReviews v2):")
    print("  • [0] No-spam             : Review thật, CÓ nhắc đến chất lượng/thuộc tính sản phẩm")
    print("                              (chất vải, form áo, độ bền, mùi thơm, vị, màu, pin...)")
    print("                              👉 Khen giao nhanh + khen sản phẩm => VẪN LÀ 0.")
    print("  • [1] Fake review         : Spam qc, seeding, để lại SĐT, link mua hàng khác...")
    print("  • [2] Review on brand only: CHỈ khen/chê shop, shipper, đóng gói, giao hàng nhanh.")
    print("                              ⛔ TUYỆT ĐỐI KHÔNG có nhận xét về thuộc tính sản phẩm.")
    print("  • [3] Non-review          : Vô nghĩa, ký tự rác, icon lặp, bài hát, copy-paste...")
    print("-" * 85)
    print("⌨️  PHÍM ĐIỀU KHIỂN:")
    print("  • Nhập 0, 1, 2, 3       : Gán nhãn tương ứng cho mẫu hiện tại.")
    print("  • Nhấn Enter (để trống) : Giữ nhãn dự đoán của Stacking.")
    print("  • Nhập 'b'              : Quay lại mẫu trước (Back).")
    print("  • Nhập 's'              : Bỏ qua mẫu này (Skip).")
    print("  • Nhập 'q'              : Lưu tiến độ và thoát (Quit).")
    print("=" * 85)

def load_data():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    parent_dir = os.path.dirname(base_dir)
    fallback_dirs = [
        base_dir,
        os.path.join(parent_dir, "Final project", "submissions"),
        os.path.join(parent_dir, "Final project", "Data"),
        os.path.join(parent_dir, "Final project")
    ]

    test_path = find_file('ds102_test.csv', fallback_dirs)
    stk_path = find_file('submission_stacking.csv', fallback_dirs)
    lgb_path = find_file('submission_lightgbm.csv', fallback_dirs)

    if not test_path:
        print("❌ Lỗi: Không tìm thấy file 'ds102_test.csv'!")
        sys.exit(1)
    if not stk_path:
        print("❌ Lỗi: Không tìm thấy file 'submission_stacking.csv'!")
        sys.exit(1)
    if not lgb_path:
        print("❌ Lỗi: Không tìm thấy file 'submission_lightgbm.csv'!")
        sys.exit(1)

    print(f"📖 Đang nạp dữ liệu:")
    print(f"  • Test      : {test_path}")
    print(f"  • Stacking  : {stk_path}")
    print(f"  • LightGBM  : {lgb_path}")

    df_test = pd.read_csv(test_path)
    sub_stk = pd.read_csv(stk_path).rename(columns={'spam_label': 'label_stk'})
    sub_lgb = pd.read_csv(lgb_path).rename(columns={'spam_label': 'label_lgb'})

    # Merge vào tập test theo ID
    df_merged = df_test.merge(sub_stk[['ID', 'label_stk']], left_on='id', right_on='ID', how='left')
    df_merged = df_merged.merge(sub_lgb[['ID', 'label_lgb']], left_on='id', right_on='ID', how='left')
    df_merged = df_merged.drop(columns=['ID_x', 'ID_y'], errors='ignore')

    return df_merged, stk_path

def select_mode(df_merged):
    mask_stk_2 = (df_merged['label_stk'] == 2)
    mask_lgb_2 = (df_merged['label_lgb'] == 2)

    count_union = (mask_stk_2 | mask_lgb_2).sum()
    count_stk = mask_stk_2.sum()
    count_diff = (mask_stk_2 ^ mask_lgb_2).sum()
    count_both = (mask_stk_2 & mask_lgb_2).sum()
    count_lgb = mask_lgb_2.sum()

    print("\n📋 CHỌN TẬP DỮ LIỆU BẠN MUỐN PHÂN LOẠI:")
    print(f"  [1] Tất cả mẫu có ít nhất 1 mô hình đoán 2  ({count_union} mẫu)  👉 KHUYẾN NGHỊ")
    print(f"  [2] Chỉ các mẫu Stacking dự đoán nhãn 2     ({count_stk} mẫu)")
    print(f"  [3] Chỉ các mẫu mà 2 mô hình BẤT ĐỒNG       ({count_diff} mẫu)")
    print(f"  [4] Chỉ các mẫu CẢ HAI mô hình cùng đoán 2  ({count_both} mẫu)")
    print(f"  [5] Chỉ các mẫu LightGBM dự đoán nhãn 2     ({count_lgb} mẫu)")

    try:
        choice = input("\n👉 Nhập số [1-5] (Nhấn Enter = 1): ").strip()
    except (EOFError, KeyboardInterrupt):
        choice = '1'

    if choice == '2':
        return df_merged[mask_stk_2].copy().reset_index(drop=True), "Stacking đoán 2"
    elif choice == '3':
        return df_merged[mask_stk_2 ^ mask_lgb_2].copy().reset_index(drop=True), "Bất đồng giữa 2 mô hình"
    elif choice == '4':
        return df_merged[mask_stk_2 & mask_lgb_2].copy().reset_index(drop=True), "Cả 2 cùng đoán 2"
    elif choice == '5':
        return df_merged[mask_lgb_2].copy().reset_index(drop=True), "LightGBM đoán 2"
    else:
        return df_merged[mask_stk_2 | mask_lgb_2].copy().reset_index(drop=True), "Ít nhất 1 mô hình đoán 2 (Tất cả)"

def print_review_block(row, current_idx, total_samples, labeled_dict):
    row_id = row['id']
    stk_lbl = row.get('label_stk', 'N/A')
    lgb_lbl = row.get('label_lgb', 'N/A')
    
    if stk_lbl == 2 and lgb_lbl == 2:
        model_str = f"Stacking=2 | LightGBM=2  ==>  🤝 CẢ 2 CÙNG ĐOÁN 2"
    elif stk_lbl == 2:
        model_str = f"Stacking=2 | LightGBM={lgb_lbl}  ==>  ⚠️ BẤT ĐỒNG (LGB đoán khác)"
    elif lgb_lbl == 2:
        model_str = f"Stacking={stk_lbl} | LightGBM=2  ==>  ⚠️ BẤT ĐỒNG (LGB đoán 2)"
    else:
        model_str = f"Stacking={stk_lbl} | LightGBM={lgb_lbl}"

    try:
        stars = '⭐' * int(row['rating'])
    except Exception:
        stars = str(row['rating'])

    comment_text = str(row.get('comment', '')).strip()

    print("\n" + "=" * 85)
    print(f"📍 TIẾN ĐỘ: [{current_idx + 1}/{total_samples}]  |  ID: {row_id}  |  Đánh giá: {stars} ({row['rating']}/5 sao)")
    print(f"🤖 DỰ ĐOÁN: {model_str}")
    print(f"📦 Danh mục: {row.get('category', 'Không rõ')}")
    print(f"🏷️ Sản phẩm: {row.get('product_name', 'Không rõ')}")
    print("-" * 85)
    print("💬 NỘI DUNG REVIEW (CẢ CÂU):")
    print("-" * 85)
    print(comment_text)
    print("=" * 85)

    if row_id in labeled_dict:
        prev_lbl = labeled_dict[row_id]
        names = {0: "0 (No-spam)", 1: "1 (Fake review)", 2: "2 (Review on brand only)", 3: "3 (Non-review)"}
        print(f"👉 Nhãn bạn đã gán trước đó: [{prev_lbl}] - {names.get(prev_lbl, '')}")

def export_submission(stk_source_path):
    final_sub_path = 'submission_postprocessed_manual.csv'
    progress_file = 'manual_labels_progress.csv'

    if not os.path.exists(progress_file):
        print("⚠️ Chưa có file tiến độ 'manual_labels_progress.csv'!")
        return

    df_labels = pd.read_csv(progress_file)
    if len(df_labels) == 0:
        print("⚠️ Chưa có mẫu nào được gán nhãn!")
        return

    manual_dict = dict(zip(df_labels['id'], df_labels['manual_label'].astype(int)))
    submission = pd.read_csv(stk_source_path)

    changed_count = 0
    for idx, row in submission.iterrows():
        sid = row['ID']
        if sid in manual_dict:
            new_l = manual_dict[sid]
            if submission.loc[idx, 'spam_label'] != new_l:
                changed_count += 1
            submission.loc[idx, 'spam_label'] = new_l

    submission.to_csv(final_sub_path, index=False)
    print("\n" + "🎉" * 20)
    print(f"✅ XUẤT SUBMISSION THÀNH CÔNG: '{final_sub_path}'")
    print(f"  • Tổng số dòng trong submission : {len(submission):,}")
    print(f"  • Số dòng đã gán nhãn thủ công  : {len(manual_dict):,}")
    print(f"  • Số dòng thực tế được sửa lại  : {changed_count:,}")
    print("\n📊 Phân bố nhãn của submission mới:")
    print(submission['spam_label'].value_counts().sort_index().to_string())
    print("🎉" * 20 + "\n")

def main():
    clear_screen()
    print_banner()

    df_merged, stk_source_path = load_data()
    df_target, mode_name = select_mode(df_merged)

    progress_file = 'manual_labels_progress.csv'
    labeled_dict = {}

    if os.path.exists(progress_file):
        try:
            df_prog = pd.read_csv(progress_file)
            labeled_dict = dict(zip(df_prog['id'], df_prog['manual_label'].astype(int)))
            print(f"\n🔄 Tìm thấy tiến độ cũ: Đã gán {len(labeled_dict)} mẫu trước đó.")
        except Exception:
            labeled_dict = {}

    total_samples = len(df_target)
    current_idx = 0

    # Tìm vị trí đầu tiên chưa gán
    while current_idx < total_samples and df_target.loc[current_idx, 'id'] in labeled_dict:
        current_idx += 1

    if current_idx >= total_samples:
        print(f"\n🎉 Bạn đã gán đủ toàn bộ {total_samples} mẫu trong tập '{mode_name}'!")
        try:
            ans = input("👉 Bạn có muốn duyệt lại từ đầu không? (y/N): ").strip().lower()
        except (EOFError, KeyboardInterrupt):
            ans = 'n'
        if ans == 'y':
            current_idx = 0
        else:
            export_submission(stk_source_path)
            return

    history_indices = []

    while current_idx < total_samples:
        clear_screen()
        print_banner()
        print(f"📂 Đang duyệt: [{mode_name}] | Đã gán nhãn: {len(labeled_dict)}/{total_samples} mẫu")

        row = df_target.loc[current_idx]
        row_id = row['id']
        default_label = int(row['label_stk'])

        print_review_block(row, current_idx, total_samples, labeled_dict)

        print("Gợi ý: [0]: No-spam | [1]: Fake review | [2]: Brand only | [3]: Non-review")
        prompt = f"👉 Nhập nhãn [0/1/2/3] (Enter = {default_label}, 'b' = Quay lại, 's' = Bỏ qua, 'q' = Lưu & Thoát): "
        
        try:
            user_choice = input(prompt).strip().lower()
        except (EOFError, KeyboardInterrupt):
            print("\n💾 Đã ngắt, đang lưu tiến độ...")
            break

        if user_choice == 'q':
            print("\n💾 Đang lưu tiến độ...")
            break
        elif user_choice == 'b':
            if history_indices:
                current_idx = history_indices.pop()
            else:
                current_idx = max(0, current_idx - 1)
            continue
        elif user_choice == 's':
            current_idx += 1
            continue
        elif user_choice == '':
            assigned_label = default_label
        elif user_choice in ['0', '1', '2', '3']:
            assigned_label = int(user_choice)
        else:
            print("❌ Nhập sai! Chỉ nhập 0, 1, 2, 3, b, s, hoặc q.")
            input("Nhấn Enter để thử lại...")
            continue

        # Lưu nhãn vào bộ nhớ
        labeled_dict[row_id] = assigned_label
        history_indices.append(current_idx)
        current_idx += 1

        # Lưu tự động ra file ngay lập tức
        df_save = pd.DataFrame(list(labeled_dict.items()), columns=['id', 'manual_label'])
        df_save.to_csv(progress_file, index=False)

    # Lưu lần cuối khi thoát vòng lặp
    df_save = pd.DataFrame(list(labeled_dict.items()), columns=['id', 'manual_label'])
    df_save.to_csv(progress_file, index=False)

    print("\n" + "=" * 85)
    print(f"💾 Tiến độ đã được lưu an toàn tại '{progress_file}'.")
    print(f"📊 Tổng số mẫu đã gán: {len(labeled_dict)}/{total_samples}")
    print("=" * 85)

    try:
        ask_export = input("\n👉 Bạn có muốn xuất file submission mới (submission_postprocessed_manual.csv) ngay bây giờ? (y/N): ").strip().lower()
    except (EOFError, KeyboardInterrupt):
        ask_export = 'n'

    if ask_export == 'y':
        export_submission(stk_source_path)

    print("\n👋 Đã hoàn tất phiên làm việc. Chúc bạn làm bài đạt điểm cao!")

if __name__ == '__main__':
    main()
