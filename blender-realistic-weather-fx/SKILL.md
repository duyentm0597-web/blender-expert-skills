---
name: blender-realistic-weather-fx
description: Dựng, chỉnh sửa và kiểm tra tuyết, băng, mưa, vũng nước, mặt đường ướt, biển, sông, thác, nước ngập, sương mù trong Blender Cycles bằng bpy, Geometry Nodes và mô phỏng vật lý. Use for photorealistic weather, snow accumulation, rain, wetness, liquid, ocean, flood and atmospheric effects in existing or new Blender scenes.
---
# Blender Realistic Weather FX

## Quy trình bắt buộc
1. Xác định loại cảnh, ảnh tham chiếu, ảnh tĩnh hay animation, khung hình, kích thước thật, camera, version thực tế `bpy.app.version`, engine, khả năng GPU và ngân sách bộ nhớ. Nếu thiếu thông tin không thiết yếu, dùng giả định rõ ràng. Mặc định Cycles, mét, chân thực; không thêm người/động vật nếu không yêu cầu.
2. Đọc đúng tài liệu theo nhu cầu, không nạp tất cả: `references/snow.md`, `references/water.md`, `references/rain.md`, `references/atmosphere-qa.md`. Tra `references/sources.md` nếu cần kỹ thuật upstream. Không khẳng định add-on đã cài hay tương thích nếu chưa kiểm chứng.
3. Giữ nguyên camera, rig, mesh, UV, vật liệu gốc khi chỉnh cảnh. Tạo collection FX có tên; chỉ thay thế dữ liệu được chính script đánh dấu sở hữu. Không xóa toàn cảnh, không ghi đè .blend nguồn. Nếu tạo cảnh mới, lưu file riêng.
4. Ưu tiên mesh/procedural cho ảnh tĩnh, Geometry Nodes instancing cho lượng hạt lớn, simulation khi có chuyển động/tương tác cần vật lý. Dùng seeded random, đơn vị mét, tránh phụ thuộc context operators. Shader PBR có roughness biến thiên, micro bump, scale hợp lý. Dùng tài nguyên có quyền sử dụng và pack texture khi bàn giao; có procedural fallback.
5. Đọc `references/atmosphere-qa.md` trước bàn giao. Chạy thử trên đúng Blender của người dùng nếu có; ghi lỗi chính xác, preview render, sửa rồi render lại. Không tuyên bố đã kiểm thử nếu chưa chạy Blender. Script mẫu `scripts/weather_demo.py` tạo scene demo riêng, không phải add-on hay fluid solver.

## Chọn kỹ thuật
| Yêu cầu | Phương pháp |
|---|---|
| Tuyết phủ xe/mái/ray | mask normal hướng lên + occlusion/raycast + mesh tích tụ |
| Tuyết rơi | instance flakes nhiều lớp, chuyển động xác định bằng seed/time |
| Mưa ảnh tĩnh | vệt mưa dạng mesh/curve, mặt ướt và puddles tách riêng |
| Mưa động | GN simulation / particle instances; va chạm, ripple, cache |
| Nước biển | Ocean modifier / displacement nhiều tần số; foam mask |
| Nước ngập tĩnh | surface mesh theo cao độ, clip giao vật thể, ripple |
| Thác/nước tràn động | Mantaflow hoặc FLIP Fluids nếu đã cài và tương thích |
| Sương | volume giới hạn khu vực, ánh sáng phân lớp |

## Đầu ra
Báo cáo ngắn: kỹ thuật chọn, giả định, collection/material, script hoặc file, trạng thái chạy thử, vấn đề chưa giải quyết. Nếu chỉ được yêu cầu tạo script thì không giả vờ đã mở Blender. Không tự cài code bên thứ ba hoặc thực thi lệnh tải về chưa kiểm tra.
