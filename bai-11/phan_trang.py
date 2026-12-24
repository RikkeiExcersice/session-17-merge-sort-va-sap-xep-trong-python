"""Phân trang kết quả tìm chuyến của FUTA."""

KEYS = {"giá tăng": lambda t: t[2], "giờ sớm": lambda t: t[1], "nhiều ghế trống": lambda t: -t[3]}


def normalize(text):
    """Có sẵn. Bỏ khoảng trắng hai đầu, đổi sang chữ thường."""
    return text.strip().lower()


def page_count(total, size):
    """Số trang cần để hiện total chuyến, mỗi trang size chuyến (total = 0 thì 0 trang)."""
    if total <= 0:
        return 0
    # Phép chia làm tròn lên bằng số nguyên: ceil(total / size) = (total + size - 1) // size
    return (total + size - 1) // size


def get_page(trips, criterion, page, size):
    """List dòng "k. FT101 05:30 250 nghìn, 12 ghế" của trang page (đếm từ 1), hoặc list một dòng thông báo."""
    if size < 1 or size > 50:
        return ["Kích thước trang phải từ 1 đến 50"]

    normalized_criterion = normalize(criterion)
    if normalized_criterion not in KEYS:
        return ["Tiêu chí không hợp lệ: %s" % criterion]

    if not trips:
        return ["Không có chuyến"]

    total_pages = page_count(len(trips), size)
    if page < 1 or page > total_pages:
        return ["Trang %d không tồn tại (có %d trang)" % (page, total_pages)]

    sorted_trips = sorted(trips, key=KEYS[normalized_criterion])

    # Vị trí bắt đầu (0-based, bao gồm) và kết thúc (0-based, không bao gồm) của trang page
    start_index = (page - 1) * size
    end_index = start_index + size
    page_trips = sorted_trips[start_index:end_index]

    result = []
    for index, (code, dep_time, price, seats) in enumerate(page_trips, start=start_index + 1):
        result.append("%d. %s %s %d nghìn, %d ghế" % (index, code, dep_time, price, seats))
    return result


if __name__ == "__main__":
    trips = [("FT105", "13:00", 290, 5), ("FT101", "05:30", 250, 12), ("FT108", "06:30", 290, 12),
             ("FT103", "09:15", 250, 0), ("FT102", "07:00", 310, 20), ("FT110", "10:00", 275, 12),
             ("FT112", "22:00", 250, 8)]
    for page in (1, 2, 3):
        print("Trang", page, "|", " | ".join(get_page(trips, "Giá tăng", page, 3)))
    print(" | ".join(get_page(trips, "nhiều ghế trống", 1, 4)))
    print(get_page(trips, "giá tăng", 4, 3), get_page(trips, "giá tăng", 1, 0))
    print(get_page([], "giờ sớm", 1, 5), get_page(trips, "rẻ nhất", 1, 5))
