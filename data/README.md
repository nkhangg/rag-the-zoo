# Bộ dữ liệu: Sở thú & khu bảo tồn ở Việt Nam

Cập nhật: 2026-11-28 · 188 file markdown · khoảng 2.3MB

## Nguồn
- **Wikipedia tiếng Việt** (phần lớn) và **Wikipedia tiếng Anh** (vài bài không có bản tiếng Việt). Giấy phép **CC BY-SA 4.0**: khi công khai phải ghi nguồn.
- **`thuc-te/`**: tổng hợp từ web chính thức và báo chí (VnExpress, Tuổi Trẻ, Thanh Niên…), viết lại bằng lời của mình. Mỗi file có `sources` (các link đã đọc) và `retrieved` (ngày lấy).

Mỗi file có frontmatter: `title`, `category`, `source`/`sources`, `license` hoặc `retrieved`. Khi ingest nên giữ `title` và nguồn làm metadata để chatbot trích được nguồn.

## Cấu trúc

| Thư mục | Nội dung |
|---|---|
| `tong-quan/` | Khái niệm (vườn quốc gia, khu bảo tồn, Ramsar, IUCN, sách đỏ…), hệ động vật, buôn bán động vật hoang dã, di sản thế giới, vườn di sản ASEAN, và **bảng danh sách** `bang-vuon-quoc-gia.md`, `bang-khu-bao-ton.md` (tên, năm thành lập, diện tích, tỉnh) |
| `vuon-quoc-gia/` | Bài chi tiết từng vườn quốc gia |
| `khu-bao-ton/` | Khu bảo tồn thiên nhiên, khu bảo tồn biển, khu dự trữ sinh quyển, khu Ramsar, vịnh Hạ Long, Tràng An… |
| `loai-quy-hiem/` | Các loài quý hiếm: sao la, voọc, chà vá, vượn, hổ, voi, gấu, tê tê, sếu đầu đỏ, rùa Hoàn Kiếm, cá cúi, sâm Ngọc Linh… |
| `so-thu/` | Bài Wikipedia về các sở thú và công viên động vật |
| `thuc-te/` | **Thông tin cho khách tham quan**: địa chỉ, giờ mở cửa, giá vé, liên hệ của sở thú, safari và trung tâm cứu hộ |

## Lưu ý khi làm RAG
- **Thông tin trong `thuc-te/` thay đổi theo thời gian** (giá vé, giờ mở cửa). Chatbot nên trả lời kèm câu "theo thông tin ngày …, nên kiểm tra lại với đơn vị". Một số chỗ các nguồn mâu thuẫn và đã được ghi rõ trong file (ví dụ giá vé Vinpearl Safari, Vườn thú Hà Nội).
- **Tình trạng hoạt động** cũng nằm trong `thuc-te/`, không có trong `so-thu/`:
  - Safari Ba Vì mới khởi công tháng 10/2026.
  - Công viên động vật hoang dã Ninh Bình chưa xong.
  - Vườn Xoài (Đồng Nai) đã đóng cửa năm 2025.
- **Hai nguồn nói khác nhau**: nếu bài Wikipedia trong `so-thu/` khác với `thuc-te/`, nên tin `thuc-te/` vì mới hơn.
- **Bài tiếng Anh**: `bge-m3` đa ngôn ngữ nên câu hỏi tiếng Việt vẫn tìm ra được. Nhưng nên dặn LLM luôn trả lời bằng tiếng Việt.
- **File bảng**: chunk theo nhóm dòng và giữ dòng tiêu đề bảng trong mỗi chunk.
- **File rất dài**: `tong-quan/he-dong-vat-viet-nam.md` (khoảng 270KB), `tong-quan/buon-ban-dong-vat-hoang-da.md` (khoảng 135KB, phần lớn nói về thế giới), `loai-quy-hiem/te-giac-mot-sung-viet-nam.md` (khoảng 117KB). Nếu thấy nhiễu thì bỏ ra hoặc gắn trọng số thấp.
- **Còn thiếu**: khoảng 30 khu bảo tồn nhỏ không có bài trên cả Wikipedia tiếng Việt lẫn tiếng Anh. Thông tin cơ bản của chúng chỉ có trong `bang-khu-bao-ton.md`.

## Danh sách file

### tong-quan (27 file)
- Animals Asia Foundation
- Danh sách khu bảo tồn thiên nhiên của Việt Nam (bảng)
- Danh sách vườn quốc gia tại Việt Nam (bảng)
- Bảo tồn động vật hoang dã
- Buôn bán động vật hoang dã
- Công ước Ramsar
- Danh mục sách đỏ động vật Việt Nam
- Danh sách di sản thế giới tại Việt Nam
- Danh sách khu bảo tồn thiên nhiên của Việt Nam
- Danh sách loài chim tại Việt Nam
- Danh sách vườn quốc gia tại Việt Nam
- Endangered Primate Rescue Center
- Hệ động thực vật hoang dã tại Việt Nam
- Hệ động vật Việt Nam
- Khu bảo tồn biển
- Khu bảo tồn tại Việt Nam
- Khu bảo tồn thiên nhiên
- Khu dự trữ sinh quyển thế giới
- Liên minh Bảo tồn Thiên nhiên Quốc tế
- List of endangered species in Vietnam
- Nuôi nhốt động vật
- Protected areas of Vietnam
- Sách đỏ Việt Nam
- Tài nguyên thiên nhiên của Việt Nam
- Vườn bách thú
- Vườn di sản ASEAN
- Vườn quốc gia

### vuon-quoc-gia (37 file)
- Vườn quốc gia Ba Bể
- Vườn quốc gia Ba Vì
- Vườn quốc gia Bạch Mã
- Vườn quốc gia Bái Tử Long
- Vườn quốc gia Bát Xát
- Vườn quốc gia Bến En
- Vườn quốc gia Bidoup – Núi Bà
- Vườn quốc gia Bù Gia Mập
- Vườn quốc gia Cát Bà
- Vườn quốc gia Cát Tiên
- Vườn quốc gia Chư Mom Ray
- Vườn quốc gia Chư Yang Sin
- Vườn quốc gia Côn Đảo
- Vườn quốc gia Cúc Phương
- Vườn quốc gia Du Già
- Vườn quốc gia Ea Sô
- Vườn quốc gia Hoàng Liên
- Vườn quốc gia Kon Ka Kinh
- Vườn quốc gia Lò Gò – Xa Mát
- Vườn quốc gia Mũi Cà Mau
- Vườn quốc gia Núi Chúa
- Vườn quốc gia Phja Oắc – Phja Đén
- Vườn quốc gia Phong Nha – Kẻ Bàng
- Vườn quốc gia Phú Quốc
- Vườn quốc gia Phước Bình
- Vườn quốc gia Pù Mát
- Vườn quốc gia Sông Thanh
- Vườn quốc gia Tà Đùng
- Vườn quốc gia Tam Đảo
- Vườn quốc gia Tràm Chim
- Vườn quốc gia U Minh Hạ
- Vườn quốc gia U Minh Thượng
- Vườn quốc gia Vũ Quang
- Vườn quốc gia Xuân Liên
- Vườn quốc gia Xuân Sơn
- Vườn quốc gia Xuân Thủy
- Vườn quốc gia Yok Đôn

### khu-bao-ton (45 file)
- Bàu Sấu
- Cần Giờ Mangrove Forest
- Cù lao Chàm
- Hồ Ba Bể
- Hòn Mun
- Khu bảo tồn biển Phú Quốc
- Khu bảo tồn biển Vịnh Nha Trang
- Khu bảo tồn đất ngập nước Láng Sen
- Khu bảo tồn Rạn Trào
- Khu bảo tồn thiên nhiên An Toàn
- Khu bảo tồn thiên nhiên Bình Châu – Phước Bửu
- Khu bảo tồn thiên nhiên đất ngập nước Vân Long
- Khu bảo tồn thiên nhiên Đồng Sơn – Kỳ Thượng
- Khu bảo tồn thiên nhiên Hang Kia – Pà Cò
- Khu bảo tồn thiên nhiên Hòn Bà
- Khu bảo tồn thiên nhiên Hữu Liên
- Khu bảo tồn thiên nhiên Kẻ Gỗ
- Khu bảo tồn thiên nhiên Kon Chư Răng
- Khu bảo tồn thiên nhiên Lung Ngọc Hoàng
- Khu bảo tồn thiên nhiên Mường La
- Khu Bảo tồn thiên nhiên Mường Nhé
- Khu bảo tồn thiên nhiên Na Hang – Lâm Bình
- Khu bảo tồn thiên nhiên Nà Hẩu
- Khu bảo tồn thiên nhiên Nam Kar
- Khu bảo tồn thiên nhiên Ngọc Linh
- Khu bảo tồn thiên nhiên Phu Canh
- Khu bảo tồn thiên nhiên Pù Hu
- Khu bảo tồn thiên nhiên Pù Luông
- Khu bảo tồn thiên nhiên rừng sến Tam Quy
- Khu bảo tồn thiên nhiên Sơn Trà
- Khu bảo tồn thiên nhiên Sốp Cộp
- Khu bảo tồn thiên nhiên Tiền Hải
- Khu dự trữ sinh quyển châu thổ sông Hồng
- Khu dự trữ sinh quyển Đồng Nai
- Khu dự trữ sinh quyển Langbiang
- Khu dự trữ sinh quyển miền tây Nghệ An
- Khu dự trữ sinh quyển Mũi Cà Mau
- Khu dự trữ sinh quyển rừng ngập mặn Cần Giờ
- Khu dự trữ sinh quyển ven biển và biển đảo Kiên Giang
- Khu rừng bảo vệ cảnh quan Đền Bà Triệu
- Quần đảo Cát Bà
- Quần thể danh thắng Tràng An
- Sơn Trà
- Vịnh Hạ Long
- Voọc Cát Bà

### loai-quy-hiem (53 file)
- Báo gấm
- Báo hoa mai
- Bò rừng
- Bò tót
- Bò xám
- Cá cúi
- Cà đác
- Cá nược
- Cá sấu Xiêm
- Cá voi
- Chà vá chân đen
- Chà vá chân đỏ
- Chà vá chân xám
- Chi Cò thìa
- Công
- Cu li chậm lùn
- Cu li lớn
- Đồi mồi
- Gà lôi lam mào trắng
- Gấu chó
- Gấu ngựa
- Hổ Đông Dương
- Hươu vàng
- Mang Trường Sơn
- Mang Vũ Quang
- Mèo cá
- Nai cà tông
- Phân họ Lan hài
- Pơ mu
- Rái cá vuốt bé
- Rùa biển
- Rùa Hoàn Kiếm
- Rùa mai mềm Thượng Hải
- Sâm Ngọc Linh
- Sao la
- Sếu đầu đỏ
- Sói lửa
- Tê giác Java
- Tê giác một sừng Việt Nam
- Tê tê Java
- Tê tê vàng
- Thông nước
- Trĩ sao
- Vích
- Voi châu Á
- Voi Việt Nam
- Voọc Cát Bà
- Voọc đen má trắng
- Voọc Hà Tĩnh
- Voọc quần đùi trắng
- Vượn đen má trắng
- Vượn đen tuyền
- Vượn mào đen phương Đông

### so-thu (6 file)
- Công viên Chăm sóc và Bảo tồn Động vật Vinpearl Safari Phú Quốc
- Công viên động vật hoang dã quốc gia Ninh Bình
- Công viên Safari Ba Vì
- Công viên Thủ Lệ
- Thảo Cầm Viên Sài Gòn
- Vườn bách thảo Hà Nội

### thuc-te (20 file)
- Trung tâm Bảo tồn Rùa Cúc Phương (Turtle Conservation Center – TCC)
- Trung tâm Bảo tồn voi, Cứu hộ động vật và Quản lý bảo vệ rừng tỉnh Đắk Lắk
- Công viên động vật hoang dã quốc gia tại Ninh Bình (dự án chưa hoàn thành)
- Công viên Safari Ba Vì (đang xây dựng)
- Trạm cứu hộ động vật hoang dã Củ Chi (Cu Chi Wildlife Rescue Station)
- Trung tâm Cứu hộ động vật hoang dã Hà Nội (Sóc Sơn)
- Trung tâm Cứu hộ Gấu Ninh Bình – BEAR SANCTUARY Ninh Binh (FOUR PAWS)
- Trung tâm Cứu hộ Gấu Việt Nam – Animals Asia (Tam Đảo)
- Trung tâm Cứu hộ Linh trưởng Nguy cấp (EPRC) – Vườn quốc gia Cúc Phương
- Công viên Văn hóa Đầm Sen – khu động vật (vườn thú, vườn chim, thủy cung)
- FLC Zoo Safari Park Quy Nhơn (Vườn thú Safari Quy Nhơn)
- Save Vietnam's Wildlife (SVW) – Trung tâm Giáo dục Bảo tồn Thú ăn thịt và Tê tê, Cúc Phương
- Khu du lịch Văn hóa Suối Tiên – khu động vật (Vương quốc Cá sấu, Giang Sơn Bách Thú, Thủy cung)
- Thảo Cầm Viên Sài Gòn
- Vinpearl Safari Phú Quốc
- Vườn thú "Vương quốc muông thú" – VinWonders Vũ Yên (Hải Phòng)
- Vườn cò Bằng Lăng (Cần Thơ)
- Vườn thú Hà Nội (Công viên Thủ Lệ)
- Vườn thú Mỹ Quỳnh (Mỹ Quỳnh Safari)
- Khu du lịch sinh thái Vườn Xoài (Đồng Nai) – đã ngừng hoạt động
