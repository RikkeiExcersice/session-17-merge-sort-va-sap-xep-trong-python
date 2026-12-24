# Phân tích và thiết kế: phân trang kết quả tìm chuyến

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về trong các bẫy |
|---|---|---|---|
| `page_count(total, size)` | `total: int` (tổng số chuyến, $\ge 0$); `size: int` (số chuyến mỗi trang, $\ge 1$) | `int`: số trang cần dùng, tính bằng làm tròn lên của `total / size` bằng số nguyên | `total = 0` trả về `0`; `total` không chia hết cho `size` (ví dụ `7` chuyến, `size = 3`) trả về `3` |
| `get_page(trips, criterion, page, size)` | `trips: list[tuple[str, str, int, int]]` (danh sách chuyến `(mã, giờ, giá, số ghế)`); `criterion: str` (tiêu chí sắp xếp); `page: int` (số trang đếm từ 1); `size: int` (kích thước trang) | `list[str]`: danh sách các dòng dạng `"k. <mã> <giờ> <giá> nghìn, <ghế> ghế"` của trang `page`, với `k` là số thứ tự trên toàn bảng (đếm từ 1), giữ ổn định thứ tự mở bán cho các chuyến bằng nhau, không sửa `trips` | `list[str]` gồm đúng 1 chuỗi thông báo theo thứ tự kiểm tra:<br>1. `size < 1` hoặc `size > 50` → `["Kích thước trang phải từ 1 đến 50"]`<br>2. `normalize(criterion)` không có trong `KEYS` → `["Tiêu chí không hợp lệ: <criterion>"]`<br>3. `trips` rỗng → `["Không có chuyến"]`<br>4. `page < 1` hoặc `page > total_pages` → `["Trang <page> không tồn tại (có <total_pages> trang)"]`<br>Trang cuối thiếu vẫn trả đúng số chuyến còn lại với số thứ tự nối tiếp toàn bảng |

## 2. Công thức số trang và vị trí

- **Công thức số trang (không dùng số thực):**
  - Nếu `total <= 0`: trả về `0`.
  - Nếu `total > 0`:
    $$\text{total\_pages} = \left\lfloor \frac{\text{total} + \text{size} - 1}{\text{size}} \right\rfloor = (\text{total} + \text{size} - 1) \mathbin{//} \text{size}$$
- **Công thức vị trí của trang `page` (đếm từ 1) trên danh sách đã sắp xếp (chỉ số 0-based):**
  - Vị trí bắt đầu (bao gồm): `start_index = (page - 1) * size`
  - Vị trí kết thúc (không bao gồm, dùng cho slice `sorted_trips[start_index:end_index]`): `end_index = start_index + size` (vị trí phần tử cuối thực tế là `min(page * size, total) - 1`).
  - Số thứ tự hiển thị (1-based) của phần tử đầu tiên trên trang là `start_index + 1`.

**Kiểm tra công thức với `size = 3` và `total` lần lượt là `0, 1, 3, 4, 7`:**

| `total` | Công thức `(total + 3 - 1) // 3` | Số trang | Trang 1 (`start:end`) | Trang 2 (`start:end`) | Trang 3 (`start:end`) |
|---|---|---|---|---|---|
| 0 | `total <= 0` → `0` | 0 | Không có | Không có | Không có |
| 1 | `(1 + 2) // 3 = 1` | 1 | `0:3` → lấy `[0]` (STT 1) | — | — |
| 3 | `(3 + 2) // 3 = 1` | 1 | `0:3` → lấy `[0..2]` (STT 1..3) | — | — |
| 4 | `(4 + 2) // 3 = 2` | 2 | `0:3` → lấy `[0..2]` (STT 1..3) | `3:6` → lấy `[3]` (STT 4) | — |
| 7 | `(7 + 2) // 3 = 3` | 3 | `0:3` → lấy `[0..2]` (STT 1..3) | `3:6` → lấy `[3..5]` (STT 4..6) | `6:9` → lấy `[6]` (STT 7) |

## 3. Giải thuật get_page và lưu đồ

**Các bước thực hiện:**

- **B1.** Kiểm tra kích thước trang: nếu `size < 1` hoặc `size > 50`, trả về `["Kích thước trang phải từ 1 đến 50"]`.
- **B2.** Chuẩn hóa tiêu chí `key_name = normalize(criterion)` (bỏ khoảng trắng hai đầu, chuyển chữ thường). Nếu `key_name` không nằm trong `KEYS`, trả về `["Tiêu chí không hợp lệ: %s" % criterion]`.
- **B3.** Kiểm tra danh sách rỗng: nếu `len(trips) == 0`, trả về `["Không có chuyến"]`.
- **B4.** Tính tổng số trang `total_pages = page_count(len(trips), size)`. Nếu `page < 1` hoặc `page > total_pages`, trả về `["Trang %d không tồn tại (có %d trang)" % (page, total_pages)]`.
- **B5.** Sắp xếp ổn định không làm thay đổi dữ liệu gốc: `sorted_trips = sorted(trips, key=KEYS[key_name])`.
- **B6.** Tính `start_index = (page - 1) * size`, `end_index = start_index + size`, cắt lát `page_trips = sorted_trips[start_index:end_index]`.
- **B7.** Duyệt `page_trips` kèm số thứ tự bắt đầu từ `start_index + 1`, định dạng từng chuyến thành `"k. <mã> <giờ> <giá> nghìn, <ghế> ghế"` và trả về danh sách kết quả.

**Lưu đồ:**

```mermaid
flowchart TD
    A(["Bắt đầu get_page(trips, criterion, page, size)"]) --> B{"size < 1 hoặc size > 50?"}
    B -- "Đúng" --> B1(["Trả: Kích thước trang phải từ 1 đến 50"])
    B -- "Sai" --> C["key_name = normalize(criterion)"]
    C --> D{"key_name in KEYS?"}
    D -- "Sai" --> D1(["Trả: Tiêu chí không hợp lệ: criterion"])
    D -- "Đúng" --> E{"trips rỗng?"}
    E -- "Đúng" --> E1(["Trả: Không có chuyến"])
    E -- "Sai" --> F["total_pages = page_count(len(trips), size)"]
    F --> G{"page < 1 hoặc page > total_pages?"}
    G -- "Đúng" --> G1(["Trả: Trang page không tồn tại (có total_pages trang)"])
    G -- "Sai" --> H["sorted_trips = sorted(trips, key=KEYS[key_name])"]
    H --> I["start = (page - 1) * size; end = start + size"]
    I --> J["Định dạng từng phần tử trong sorted_trips[start:end] với STT từ start + 1"]
    J --> K(["Trả danh sách dòng kết quả"])
```

## 4. Vì sao cần cách xếp ổn định

Khi ứng dụng gọi lại hàm sắp xếp ở mỗi lần khách chuyển trang, thuật toán **không ổn định** không đảm bảo giữ nguyên thứ tự tương đối giữa các phần tử có cùng khóa sắp xếp (ví dụ: cùng giá vé). Nếu thứ tự của nhóm phần tử bằng nhau thay đổi giữa hai lần gọi, ranh giới cắt trang sẽ chia sai nhóm đó: một chuyến có thể bị đẩy sang trang sau (nên xuất hiện ở cả hai trang), còn một chuyến khác bị đẩy về trang trước (nên không xuất hiện ở trang nào).

**Ví dụ minh họa (3 chuyến cùng giá 250 nghìn, kích thước trang `size = 2`):**

Giả sử danh sách mở bán từ máy chủ là:
- `FT101` (250 nghìn)
- `FT103` (250 nghìn)
- `FT112` (250 nghìn)

- **Với thuật toán không ổn định:**
  - Lần gọi lấy **Trang 1**: giả sử thứ tự sau khi xếp là `[FT101, FT103, FT112]` → Trang 1 hiển thị `1. FT101`, `2. FT103`.
  - Lần gọi lấy **Trang 2**: do không ổn định, các chuyến cùng giá 250 đổi chỗ thành `[FT112, FT101, FT103]` → Trang 2 (vị trí thứ 3) hiển thị `3. FT103`.
  - **Hậu quả:** Khách thấy `FT103` xuất hiện ở **cả Trang 1 và Trang 2**, trong khi `FT112` biến mất hoàn toàn.
- **Với `sorted` của Python (Timsort — ổn định):**
  - Mọi lần gọi đều giữ nguyên thứ tự mở bán `[FT101, FT103, FT112]` cho các chuyến cùng giá.
  - Trang 1 luôn là `[FT101, FT103]`, Trang 2 luôn là `[FT112]`. Ghép mọi trang lại thu được đúng một lần mỗi chuyến.

## 5. Bộ dữ liệu thử

Sử dụng `TRIPS` (7 chuyến) từ `phan_trang.py` và các dữ liệu biên để phủ đủ 5 bẫy:

| Đầu vào | Kết quả mong đợi | Kết quả chạy thật |
|---|---|---|
| **Bẫy 1 (trải qua 2 trang):** `trips = [("FT101", "05:30", 250, 12), ("FT103", "09:15", 250, 0), ("FT112", "22:00", 250, 8)]`, `criterion = "giá tăng"`, `size = 2`, lấy trang 1 và 2 | Trang 1: `["1. FT101 05:30 250 nghìn, 12 ghế", "2. FT103 09:15 250 nghìn, 0 ghế"]`; Trang 2: `["3. FT112 22:00 250 nghìn, 8 ghế"]` | Trang 1: `["1. FT101 05:30 250 nghìn, 12 ghế", "2. FT103 09:15 250 nghìn, 0 ghế"]`; Trang 2: `["3. FT112 22:00 250 nghìn, 8 ghế"]` |
| **Bẫy 2 (trang cuối thiếu):** `get_page(TRIPS, "giá tăng", 3, 3)` | `["7. FT102 07:00 310 nghìn, 20 ghế"]` | `["7. FT102 07:00 310 nghìn, 20 ghế"]` |
| **Bẫy 3 (số trang ngoài khoảng):** `get_page(TRIPS, "giá tăng", 0, 3)` và `get_page(TRIPS, "giá tăng", 4, 3)` | `["Trang 0 không tồn tại (có 3 trang)"]` và `["Trang 4 không tồn tại (có 3 trang)"]` | `["Trang 0 không tồn tại (có 3 trang)"]` và `["Trang 4 không tồn tại (có 3 trang)"]` |
| **Bẫy 4 (thứ tự kiểm tra — rỗng + tiêu chí sai):** `get_page([], "rẻ nhất", 1, 5)` | `["Tiêu chí không hợp lệ: rẻ nhất"]` | `["Tiêu chí không hợp lệ: rẻ nhất"]` |
| **Bẫy 4 (rỗng + kích thước sai & chuẩn hóa tiêu chí):** `get_page([], "rẻ", 9, 0)` và `get_page(TRIPS, " Nhiều ghế trống ", 1, 4)` | `["Kích thước trang phải từ 1 đến 50"]` và 4 dòng theo thứ tự mã `FT102, FT101, FT108, FT110` | `["Kích thước trang phải từ 1 đến 50"]` và 4 dòng theo thứ tự mã `FT102, FT101, FT108, FT110` |
| **Bẫy 5 (không sửa dữ liệu & hiệu năng):** Kiểm tra `TRIPS` sau khi gọi `get_page`; chạy 10.000 chuyến, đọc 100 trang 50 chuyến | `TRIPS` giữ nguyên thứ tự gốc; thời gian chạy < 3 giây | `TRIPS` không đổi; chạy 100 trang trên 10.000 chuyến hết ~0.4 giây (< 3 giây) |

## 6. Độ phức tạp

- **Một lần gọi `get_page(trips, criterion, page, size)`** với $n$ chuyến và kích thước trang $s$:
  - Các bước kiểm tra hợp lệ và chuẩn hóa chuỗi: $O(1)$.
  - Sắp xếp toàn bộ $n$ chuyến bằng `sorted` (Timsort): thời gian $O(n \log n)$, bộ nhớ phụ $O(n)$.
  - Cắt lát và định dạng tối đa $s$ dòng của trang: $O(s)$ thời gian và $O(s)$ bộ nhớ cho kết quả.
  - **Tổng chi phí một lần gọi:** thời gian $O(n \log n + s) = O(n \log n)$ (do $s \le 50$), bộ nhớ phụ $O(n)$.
- **Khi khách đọc liên tiếp $p$ trang:**
  - Vì mỗi lần đổi trang đều gọi lại `get_page` và sắp xếp lại từ đầu toàn bộ $n$ chuyến, tổng chi phí thời gian là:
    $$O(p \cdot n \log n)$$
- **Ý tưởng giảm chi phí:**
  - **Sắp xếp một lần và lưu đệm (cache):** Khi khách chọn một tiêu chí sắp xếp, hệ thống sắp xếp danh sách $n$ chuyến đúng **một lần duy nhất** ($O(n \log n)$) và lưu tạm kết quả đã sắp xếp (theo phiên tìm kiếm và tiêu chí). Mỗi lần khách lật sang trang mới, chỉ cần cắt lát `[start_index:end_index]` và định dạng $s$ dòng với chi phí $O(s)$. Khi đó tổng chi phí để đọc $p$ trang giảm mạnh từ $O(p \cdot n \log n)$ xuống còn $O(n \log n + p \cdot s)$.
