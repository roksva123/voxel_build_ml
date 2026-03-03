# Voxel Builder 3D - Hand Gesture Control

Aplikasi pembuat model 3D Voxel yang dikontrol sepenuhnya menggunakan gerakan tangan melalui webcam.

## 📦 Instalasi

1. Pastikan Python 3.10+ terinstall.
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Jalankan aplikasi:
   ```bash
   python main.py
   ```

## 🎮 Kontrol Gesture

Pastikan pencahayaan ruangan cukup terang agar tangan terdeteksi dengan baik.

### 🤚 Tangan Kiri (Kamera)
| Gesture | Aksi |
| :--- | :--- |
| **Geser** (Kiri/Kanan/Atas/Bawah) | Rotasi Kamera (Orbit) |
| **Pinch** (Jempol + Telunjuk) | Zoom In |
| **Buka Lebar** | Zoom Out / Idle |
| **Buka Semua Jari** (5 Jari) | Reset Kamera |

### ✋ Tangan Kanan (Voxel)
| Gesture | Aksi |
| :--- | :--- |
| **Telunjuk Lurus** | Pointer (Preview posisi) |
| **Pinch** (Jempol + Telunjuk) | **PLACE** Voxel (Gambar) |
| **Kepalan Tangan** (Fist) | **DELETE** Voxel |
| **Peace** (Dua Jari) | Ganti Warna (Cycle) |

## ⌨️ Keyboard Shortcuts

- **Q**: Quit
- **R**: Reset Camera
- **C**: Clear All Voxels
- **S**: Export to `.OBJ`
- **SPACE**: Screenshot
- **1-6**: Pilih Warna Manual

## 📐 Teknis

- **Grid**: 32x32x32
- **Mapping Z-Axis**: Kedalaman (Z) ditentukan oleh ukuran telapak tangan kanan.
  - Tangan mendekat ke kamera (besar) = Voxel maju (Depan).
  - Tangan menjauh (kecil) = Voxel mundur (Belakang).

## 📤 Export ke Blender

1. Tekan **S** di aplikasi.
2. File `output.obj` akan muncul di folder `exports/`.
3. Buka Blender -> File -> Import -> Wavefront (.obj).
4. Pilih `output.obj`.
5. (Opsional) Tambahkan modifier "Remesh" -> "Blocks" di Blender untuk mempertegas bentuk voxel jika ingin digabungkan.

---
Created with Python, MediaPipe, & OpenGL.
