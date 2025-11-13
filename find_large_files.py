import os
import sys

def format_bytes(size_bytes):
    """
    ฟังก์ชันสำหรับแปลง bytes เป็น KB, MB, GB ให้อ่านง่าย
    """
    if size_bytes >= 1024**3: # GB
        return f"{size_bytes / 1024**3:.2f} GB"
    elif size_bytes >= 1024**2: # MB
        return f"{size_bytes / 1024**2:.2f} MB"
    elif size_bytes >= 1024: # KB
        return f"{size_bytes / 1024:.2f} KB"
    else:
        return f"{size_bytes} bytes"

# --- 1. รับ Input จากผู้ใช้ ---
print("--- 💾 Find Large Files Script ---")
print("สคริปต์นี้จะสแกนหาไฟล์ที่ใหญ่กว่าขนาดที่กำหนด (ปลอดภัย - ไม่ลบไฟล์)")

# 1.1 ถาม Path
scan_path = input("ป้อน Path ที่ต้องการสแกน (เช่น D:\\ หรือ C:\\Users\\User): ").strip()
if not os.path.isdir(scan_path):
    print(f"!! ERROR: ไม่พบ Path '{scan_path}' หรือไม่ใช่โฟลเดอร์")
    sys.exit() # ออกจากโปรแกรม

# 1.2 ถามขนาด (MB)
try:
    size_mb_limit = int(input("ป้อนขนาดขั้นต่ำ (MB) ที่ต้องการค้นหา (เช่น 500 สำหรับ 500MB): ").strip())
    if size_mb_limit <= 0:
        raise ValueError
except ValueError:
    print("!! ERROR: ต้องป้อนตัวเลข (MB) ที่มากกว่า 0")
    sys.exit()

# แปลง MB เป็น Bytes
limit_in_bytes = size_mb_limit * 1024 * 1024

print("-" * 30)
print(f"กำลังสแกน: {scan_path}")
print(f"ค้นหาไฟล์ที่ใหญ่กว่า: {size_mb_limit} MB ({format_bytes(limit_in_bytes)})")
print("... (อาจใช้เวลานาน โปรดรอ) ...")

# --- 2. เริ่มสแกน (os.walk) ---
found_files = [] # เก็บ (file_size, file_path)
errors_count = 0

for dirpath, dirnames, filenames in os.walk(scan_path):
    for filename in filenames:
        try:
            # สร้าง Path แบบเต็ม
            file_path = os.path.join(dirpath, filename)
            
            # (ข้าม Symlinks ที่พัง หรือไฟล์ที่แปลกๆ)
            if not os.path.isfile(file_path):
                continue
                
            # ดึงขนาดไฟล์
            file_size = os.path.getsize(file_path)
            
            # ตรวจสอบขนาด
            if file_size > limit_in_bytes:
                found_files.append((file_size, file_path))
                
        except (PermissionError, FileNotFoundError, OSError):
            # (ข้ามไฟล์ที่อ่านไม่ได้ เช่น ไฟล์ระบบ, ไฟล์ที่ถูกล็อค)
            errors_count += 1
            continue
        except Exception as e:
            # (Error อื่นๆ ที่คาดไม่ถึง)
            print(f"!! Unexpected Error on {file_path}: {e}")
            errors_count += 1

# --- 3. สรุปผลลัพธ์ ---
print("-" * 30)

if errors_count > 0:
    print(f"(หมายเหตุ: ข้ามไฟล์/โฟลเดอร์ที่ไม่มีสิทธิ์เข้าถึง {errors_count} รายการ)")

if not found_files:
    print(f"✅ ไม่พบไฟล์ที่ใหญ่กว่า {size_mb_limit} MB")
    sys.exit()

# --- 4. จัดเรียงและแสดงผล (ใหญ่สุดก่อน) ---
found_files.sort(reverse=True, key=lambda x: x[0])

print(f"✅ พบไฟล์ขนาดใหญ่ทั้งหมด {len(found_files)} ไฟล์ (เรียงจากใหญ่สุด):")
for size, path in found_files:
    # [{ขนาด:>10}] -> คือการจัดชิดขวา ให้สวยงาม
    print(f"  [{format_bytes(size):>10}] - {path}")