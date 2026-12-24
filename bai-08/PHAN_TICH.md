# Phân tích lỗi: kiểm tra bảng xếp hạng chuyến

## 1. Chạy tay mã hiện tại

Mã nguồn hiện tại:

```python
for k in range(len(ranking)):
    a, b = ranking[k], ranking[k + 1]
    if a[1] >= b[1]:
        return "Sai ở vị trí %d: %s đứng trước %s" % (k + 1, a[2], b[2])
```

Chạy tay trên bảng **máy chủ A** (`dung = [("05:30", 250, "FT101"), ("09:15", 250, "FT103"), ("10:00", 275, "FT110"), ("06:30", 290, "FT108")]`, độ dài 4) và **tuyến một chuyến** (`[("07:00", 310, "FT102")]`, độ dài 1):

| Bảng | k | Cặp được so | Kết quả |
|---|---|---|---|
| Máy chủ A | 0 | `a = ("05:30", 250, "FT101")`, `b = ("09:15", 250, "FT103")` | `a[1] >= b[1]` (`250 >= 250`) là `True` → trả về `"Sai ở vị trí 1: FT101 đứng trước FT103"` (dừng sớm, không xét tiếp `k = 1, 2, 3`) |
| Tuyến một chuyến | 0 | `ranking[0] = ("07:00", 310, "FT102")`, `ranking[1]` không tồn tại | Phát sinh lỗi `IndexError: list index out of range` tại dòng `a, b = ranking[k], ranking[k + 1]` |

## 2. Lỗi báo sai bảng đúng

- **Dòng gây lỗi:** Dòng 5 (`if a[1] >= b[1]:`).
- **Quy tắc bị hiểu sai:** Theo đặc tả, quy tắc sắp xếp là **giá tăng dần; cùng giá thì giờ khởi hành sớm đứng trước** (và hai chuyến trùng cả giá lẫn giờ đứng theo thứ tự nào cũng hợp lệ). Việc dùng toán tử `>=` đã coi mọi cặp chuyến có **giá bằng nhau** (`a[1] == b[1]`) đều là vi phạm, dẫn đến báo sai oan bảng đúng của máy chủ A tại cặp `FT101` (250, 05:30) và `FT103` (250, 09:15).

## 3. Lỗi IndexError

- **Dòng gây lỗi:** Dòng 3 (`for k in range(len(ranking)):`) kết hợp dòng 4 (`a, b = ranking[k], ranking[k + 1]`).
- **Nguyên nhân:** Một bảng có `n` phần tử chỉ có `n - 1` cặp kề nhau (chỉ số `k` từ `0` đến `n - 2`). Khi vòng lặp chạy đến `k = len(ranking) - 1`, biểu thức `ranking[k + 1]` truy cập `ranking[len(ranking)]` vượt quá phạm vi list nên gây `IndexError`.
- **Vì sao máy chủ B và C không báo lỗi Python dù cùng vòng lặp:**
  - Cả hai bảng đều có cặp kích hoạt lệnh `return` **trước khi** `k` đạt đến phần tử cuối (`len(ranking) - 1 = 2`).
  - Cụ thể: máy chủ B dừng ngay ở `k = 0` (`250 >= 250`); máy chủ C qua `k = 0` (`250 >= 290` là `False`) và dừng ở `k = 1` (`290 >= 275` là `True`). Vòng lặp không bao giờ đi tới `k = 2` nên không truy cập `ranking[3]`.

## 4. Điều kiện còn thiếu

- **Sau khi đổi `>=` thành `>`, máy chủ B không còn bị phát hiện sai.**
- **Vì sao:** Ở máy chủ B (`sai_gio = [("09:15", 250, "FT103"), ("05:30", 250, "FT101"), ("10:00", 275, "FT110")]`):
  - `k = 0`: `a[1] > b[1]` (`250 > 250`) là `False` → bỏ qua cặp sai giờ `FT103` (09:15) đứng trước `FT101` (05:30).
  - `k = 1`: `a[1] > b[1]` (`250 > 275`) là `False`.
  - Đến `k = 2`: nếu chưa sửa vòng lặp sẽ gặp `IndexError`; nếu đã sửa vòng lặp sẽ trả về `"Đúng thứ tự"` (bỏ lọt bảng sai).
- **Điều kiện còn thiếu:** Chưa kiểm tra tiêu chí phụ (giờ khởi hành) khi hai chuyến có **giá bằng nhau**, tức là trường hợp `a[1] == b[1]` và `a[0] > b[0]`.

## 5. Điều kiện đúng hai cách

**Cách 1 — So sánh tuple `(giá, giờ)`:**

```python
if (a[1], a[0]) > (b[1], b[0]):
    return "Sai ở vị trí %d: %s đứng trước %s" % (k + 1, a[2], b[2])
```

**Cách 2 — Dùng `if` lồng nhau:**

```python
if a[1] > b[1]:
    return "Sai ở vị trí %d: %s đứng trước %s" % (k + 1, a[2], b[2])
elif a[1] == b[1]:
    if a[0] > b[0]:
        return "Sai ở vị trí %d: %s đứng trước %s" % (k + 1, a[2], b[2])
```

**Chạy tay cả hai cách trên máy chủ B** (`[("09:15", 250, "FT103"), ("05:30", 250, "FT101"), ("10:00", 275, "FT110")]`):

- Tại `k = 0`: `a = ("09:15", 250, "FT103")`, `b = ("05:30", 250, "FT101")`.
- **Cách 1:** So `(250, "09:15") > (250, "05:30")`. Phần tử đầu `250 == 250` nên Python so tiếp phần tử thứ hai: `"09:15" > "05:30"` là `True` → trả về `"Sai ở vị trí 1: FT103 đứng trước FT101"`.
- **Cách 2:** Kiểm tra `a[1] > b[1]` (`250 > 250`) là `False` → vào nhánh `elif a[1] == b[1]` (`250 == 250` là `True`) → kiểm tra tiếp `a[0] > b[0]` (`"09:15" > "05:30"` là `True`) → trả về `"Sai ở vị trí 1: FT103 đứng trước FT101"`.

## 6. Lỗi và loại bảng bị ảnh hưởng

| Lỗi | Bảng đúng | Bảng sai giờ | Bảng sai giá | Bảng rỗng | Bảng một chuyến |
|---|---|---|---|---|---|
| Vòng lặp `range(len(ranking))` thừa 1 bước | Bị `IndexError` ở phần tử cuối (nếu không dừng sớm bởi lỗi `>=`) | Bị `IndexError` nếu cặp sai giờ bị lọt qua tới cuối bảng | Không lộ lỗi vì `return` sớm khi gặp cặp sai giá | Không ảnh hưởng (`range(0)` không chạy) | Bị `IndexError` ngay tại `k = 0` |
| Dùng `>=` thay vì `>` | Báo sai oan khi có hai chuyến cùng giá (như máy chủ A) | Báo sai "trùng hợp" vì giá bằng nhau, không phải do bắt đúng lỗi giờ | Không ảnh hưởng | Không ảnh hưởng | Không ảnh hưởng |
| Thiếu điều kiện xét giờ khi cùng giá | Không ảnh hưởng | Bị bỏ lọt hoàn toàn (trả `"Đúng thứ tự"` nếu đã sửa 2 lỗi trên) | Không ảnh hưởng | Không ảnh hưởng | Không ảnh hưởng |

## 7. Độ phức tạp, so với xếp lại

- **Số phép so sánh cặp nhiều nhất:** Với bảng `n` chuyến:
  - Nếu `n <= 1`: `0` phép so sánh.
  - Nếu `n >= 2`: tối đa `n - 1` phép so sánh cặp kề nhau (xảy ra khi bảng đúng thứ tự hoặc cặp vi phạm nằm ở cuối bảng).
- **Độ phức tạp của `check_ranking`:**
  - Thời gian: $O(n)$ trong trường hợp xấu nhất (tốt nhất $O(1)$ nếu sai ngay ở cặp đầu).
  - Bộ nhớ phụ: $O(1)$ (chỉ dùng biến chạy `k` và tham chiếu `a, b`, không tạo list mới).
- **So với cách xếp lại bằng `sorted` rồi so sánh hai list (`ranking == sorted(ranking, key=lambda t: (t[1], t[0]))`):**
  - **Thời gian:** `sorted` tốn $O(n \log n)$ (cộng thêm $O(n)$ để so hai list), chậm hơn $O(n)$ của cách duyệt kề nhau và không thể dừng sớm ngay ở cặp sai đầu tiên. Ngoài ra, so hai list không trực tiếp cho biết vị trí cặp kề nhau đầu tiên bị sai để in thông báo.
  - **Bộ nhớ phụ:** `sorted` phải cấp phát list mới và bộ nhớ tạm cho Timsort, tốn $O(n)$, trong khi duyệt kề nhau chỉ tốn $O(1)$.

## 8. Bộ dữ liệu thử

| Dữ liệu | Kết quả mong đợi | Kết quả sau khi sửa |
|---|---|---|
| `[]` (bảng rỗng) | `Đúng thứ tự` | `Đúng thứ tự` |
| `[("07:00", 310, "FT102"), ("07:00", 310, "FT112")]` (trùng cả giá lẫn giờ) | `Đúng thứ tự` | `Đúng thứ tự` |
| `[("05:30", 250, "FT101"), ("06:30", 275, "FT105"), ("10:00", 290, "FT110"), ("08:00", 290, "FT108")]` (cặp sai ở cuối bảng) | `Sai ở vị trí 3: FT110 đứng trước FT108` | `Sai ở vị trí 3: FT110 đứng trước FT108` |
| `[("08:00", 300, "FT201"), ("07:00", 250, "FT202"), ("09:00", 275, "FT203")]` (cặp sai ở đầu bảng) | `Sai ở vị trí 1: FT201 đứng trước FT202` | `Sai ở vị trí 1: FT201 đứng trước FT202` |
