<!--
  Copyright 2026 HouHackathon-CHP

  Licensed under the Apache License, Version 2.0 (the "License");
  you may not use this file except in compliance with the License.
  You may obtain a copy of the License at

      http://www.apache.org/licenses/LICENSE-2.0

  Unless required by applicable law or agreed to in writing, software
  distributed under the License is distributed on an "AS IS" BASIS,
  WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
  See the License for the specific language governing permissions and
  limitations under the License.
-->

# Hướng dẫn sử dụng

Trang này đi qua từng màn hình thật của **Web Portal** và **ứng dụng Android**, theo đúng thứ tự một người dân sẽ dùng. Ảnh chụp từ bản chạy local (xem [Khởi chạy Local Stack](../getting-started/local-setup.md)), dữ liệu là dữ liệu mở Hà Nội đã nạp sẵn.

!!! tip "Không cần đăng nhập để tra cứu"
    Bản đồ, xe buýt, đỗ xe, không khí, y tế, trường học, du lịch và 126 xã/phường **tra cứu công khai**. Chỉ khi **gửi phản ánh**, đặt lịch, làm khảo sát hoặc dùng chức năng điều hành mới cần đăng nhập.

---

## Phần A. Web Portal

Mở **`http://localhost:3000`** (bản chính thức: [opencity.id.vn](https://opencity.id.vn/)).

### A1. Trung tâm Đô thị

Màn hình đầu tiên là bảng tổng quan: bốn thẻ chỉ số (chất lượng không khí, xe buýt và điểm đỗ, xã/phường, du lịch và di tích), bản đồ 3D trực tuyến và danh sách tổng hợp bên phải.

<figure markdown>
  ![Trung tâm Đô thị](../assets/screens/web-dashboard.jpg)
  <figcaption>Trung tâm Đô thị: thanh bên trái là menu, giữa là bốn chỉ số và bản đồ 3D.</figcaption>
</figure>

| Vùng trên màn hình | Dùng để làm gì |
| --- | --- |
| **Thanh bên trái** | Chuyển giữa các nhóm: Tổng quan, Báo cáo & Phản ánh, Môi trường & Bản đồ, Giao thông đô thị. Ô *Tìm nhanh tính năng* lọc ngay trong 60 dịch vụ |
| **Bốn thẻ chỉ số** | Số liệu hiện tại: AQI trung bình, số tuyến buýt và điểm đỗ, số xã/phường, số điểm du lịch |
| **Bản đồ 3D** | Các nút lọc phía trên (Không khí, 126 Xã/Phường, Du lịch, Đỗ xe, Y tế, Giáo dục, Phản ánh) bật hoặc tắt từng lớp dữ liệu |
| **Nút mặt trăng** (góc phải trên) | Chuyển giao diện sáng/tối |

Giao diện tối giúp đỡ chói khi dùng ban đêm:

<figure markdown>
  ![Giao diện tối](../assets/screens/web-dashboard-dark.jpg)
  <figcaption>Giao diện tối của cùng màn hình.</figcaption>
</figure>

Trên điện thoại, cùng trang tự đổi bố cục một cột; thanh bên thu vào nút menu:

<div class="phone-grid" markdown>

<figure markdown>
  ![Giao diện web trên điện thoại](../assets/screens/web-mobile-dashboard.jpg)
  <figcaption>Web Portal khi mở bằng trình duyệt điện thoại.</figcaption>
</figure>

</div>

### A2. Tra cứu xe buýt

Menu **Giao thông đô thị → Tra cứu Xe buýt OSM** có bốn thẻ: *Tra cứu tuyến xe*, *Tìm đường xe buýt*, *Điểm dừng* và *Tổng quan mạng lưới*.

**Tra cứu tuyến xe.** Gõ số tuyến (01, 32, BRT…) hoặc tên bến vào ô tìm kiếm, lọc theo *Buýt thường*, *Buýt nhanh BRT*, *Buýt điện*. Bấm một tuyến để vẽ lộ trình lên bản đồ.

<figure markdown>
  ![Tra cứu tuyến xe buýt](../assets/screens/web-bus-routes.jpg)
  <figcaption>Tra cứu 184 tuyến, mỗi tuyến vẽ được lên bản đồ 3D.</figcaption>
</figure>

**Tìm đường xe buýt.** Trình duyệt hỏi quyền vị trí. Khi cho phép, điểm xuất phát tự điền là **vị trí của bạn** cùng **bến gần nhất**, bản đồ tự phóng vào chỗ bạn đứng (chấm xanh có mũi tên chỉ hướng). Bạn chỉ cần nhập điểm đến, hoặc bấm một gợi ý nhanh như *Đại học Bách Khoa*, *Hồ Hoàn Kiếm*.

<figure markdown>
  ![Tìm đường xe buýt](../assets/screens/web-bus-find.jpg)
  <figcaption>Nhập điểm muốn đến, hoặc chọn gợi ý nhanh; chọn "Tùy chọn điểm đi khác" nếu không xuất phát từ chỗ đang đứng.</figcaption>
</figure>

Bấm **Tìm tuyến xe buýt nhanh nhất** để nhận tối đa vài phương án. Mỗi phương án cho biết số tuyến, thời gian ước tính, số trạm dừng, đoạn đi bộ đến trạm đón và lượng CO₂ tiết kiệm so với xe máy. Bản đồ vẽ đoạn đi bộ bằng nét đứt bám theo đường phố, đoạn đi xe bằng nét liền, kèm các ghim **đón xe**, **chuyển tuyến**, **xuống xe**.

<figure markdown>
  ![Kết quả tìm đường xe buýt](../assets/screens/web-bus-result.jpg)
  <figcaption>Kết quả: Tuyến 34, đi bộ 64 m đến trạm đón rồi đi 14 trạm.</figcaption>
</figure>

**Điểm dừng.** 5.052 điểm dừng, tìm theo tên đường hoặc khu vực; mỗi thẻ liệt kê các tuyến đi qua.

<figure markdown>
  ![Danh sách điểm dừng](../assets/screens/web-bus-stops.jpg)
  <figcaption>Danh sách điểm dừng kèm các tuyến đi qua.</figcaption>
</figure>

### A3. Chỉ đường đến bệnh viện, trường học, di tích, bãi đỗ xe

Ở các trang **Y tế**, **Giáo dục**, **Du lịch** và **Điểm đỗ xe**, bấm một địa điểm trong danh sách. Một thẻ nổi hiện ở góc bản đồ với ba nút:

| Nút | Hành động |
| --- | --- |
| **Xe buýt** (nhấn mạnh, nằm đầu) | Chuyển sang trang tra cứu xe buýt và tìm tuyến đến địa điểm này |
| **Đi bộ** | Vẽ đường đi bộ bám theo vỉa hè (nét đứt) |
| **Xe cộ** | Vẽ đường cho ô tô, xe máy |

Thẻ cho biết quãng đường và thời gian dự kiến. Trong lúc bạn di chuyển, vị trí và hướng nhìn cập nhật liên tục; nếu đi chệch lộ trình quá khoảng 45 m, hệ thống tự tìm lại đường từ chỗ bạn đứng.

<figure markdown>
  ![Chỉ đường đến bệnh viện](../assets/screens/web-directions.jpg)
  <figcaption>Chỉ đường đi bộ đến bệnh viện: 625 m, khoảng 8 phút.</figcaption>
</figure>

Các trang tra cứu còn lại có cùng cách dùng:

| Trang | Ảnh | Bạn tìm được |
| --- | --- | --- |
| **Y tế & Nhà thuốc** | [xem ảnh](#a3-y-te) | 451 cơ sở: bệnh viện, phòng khám, nhà thuốc, cấp cứu 24/7 |
| **Giáo dục** | [xem ảnh](#a3-giao-duc) | 1.678 trường học và cơ sở đào tạo |
| **Du lịch & Di tích** | [xem ảnh](#a3-du-lich) | 387 điểm du lịch, danh lam, di tích |
| **Điểm đỗ xe** | [xem ảnh](#a3-do-xe) | 994 bãi đỗ: sức chứa, hình thức thu phí, mở 24/7, có bảo vệ |

<a id="a3-y-te"></a>
<figure markdown>
  ![Y tế & Nhà thuốc](../assets/screens/web-healthcare.jpg)
  <figcaption>Y tế & Nhà thuốc: lọc theo loại, theo quận, ô tìm kiếm có gợi ý nhanh.</figcaption>
</figure>

<a id="a3-giao-duc"></a>
<figure markdown>
  ![Giáo dục](../assets/screens/web-education.jpg)
  <figcaption>Giáo dục: trường học theo cấp và quận/huyện.</figcaption>
</figure>

<a id="a3-du-lich"></a>
<figure markdown>
  ![Du lịch](../assets/screens/web-tourism.jpg)
  <figcaption>Du lịch & Di tích Hà Nội.</figcaption>
</figure>

<a id="a3-do-xe"></a>
<figure markdown>
  ![Điểm đỗ xe](../assets/screens/web-parking.jpg)
  <figcaption>Điểm đỗ xe: lọc ô tô, xe máy, gửi chung, đỗ xe lòng đường.</figcaption>
</figure>

### A4. Không khí & VN-AQI

Màn hình hiển thị chỉ số AQI trung bình, số trạm đo đang hoạt động, khu vực tốt nhất và khu vực cần lưu ý; chọn một trạm trên bản đồ để xem PM2.5, PM10 và khuyến nghị sức khỏe. Khi có cảnh báo khẩn, dải đỏ phía trên nêu rõ nội dung và dẫn sang Bảng tin.

<figure markdown>
  ![Không khí và VN-AQI](../assets/screens/web-air-quality.jpg)
  <figcaption>Chất lượng không khí và danh sách trạm quan trắc.</figcaption>
</figure>

### A5. Bản đồ 126 Xã/Phường

Tìm theo tên xã/phường, lọc theo quận/huyện, bật chế độ 2D/3D. Mỗi thẻ cho biết diện tích, dân số ước tính và số đường dây nóng của đơn vị.

<figure markdown>
  ![Bản đồ 126 xã phường](../assets/screens/web-ward-map.jpg)
  <figcaption>Bản đồ đơn vị hành chính với ranh giới từng xã/phường.</figcaption>
</figure>

### A6. Đăng nhập và gửi phản ánh

Bấm **Đăng nhập** ở góc phải trên. Trình duyệt chuyển sang trang đăng nhập **DX-OS** (Keycloak). Nhập tài khoản rồi bấm **Sign In**; chưa có tài khoản thì bấm **Register**, hệ thống tự gán vai trò *công dân* và đưa về Web Portal.

<figure markdown>
  ![Đăng nhập DX-OS](../assets/screens/keycloak-login.jpg)
  <figcaption>Trang đăng nhập dùng chung cho Web và Android.</figcaption>
</figure>

Sau khi đăng nhập, các mục *Phản ánh hiện trường*, *Bản đồ Phản ánh*, *Tin & Cảnh báo* cho phép gửi phản ánh kèm vị trí và ảnh, đồng thời theo dõi tiến độ xử lý. Menu tự ẩn những mục bạn không có quyền (xem [Xác thực & Phân quyền](../architecture/auth-rbac.md)).

---

## Phần B. Ứng dụng Android

Các ảnh dưới đây chụp trên máy ảo **Pixel 6a** (Android Studio Emulator). Cách cài và kết nối xem [Ứng dụng Android](../modules/mobile-app.md).

### B1. Khám phá

<div class="phone-grid" markdown>

<figure markdown>
  ![Màn hình Khám phá](../assets/screens/app-home.jpg)
  <figcaption>Khám phá: nút gửi phản ánh, bản đồ và 12 dịch vụ</figcaption>
</figure>

<figure markdown>
  ![Phản ánh](../assets/screens/app-reports.jpg)
  <figcaption>Phản ánh: yêu cầu đăng nhập trước khi gửi</figcaption>
</figure>

<figure markdown>
  ![Tin tức](../assets/screens/app-news.jpg)
  <figcaption>Tin tức & cảnh báo</figcaption>
</figure>

</div>

- **Khám phá**: nút *Gửi phản ánh* và *Bản đồ* ở đầu trang; bên dưới là 12 dịch vụ. Con số nhỏ trên biểu tượng là số điểm dữ liệu (184 tuyến buýt, 994 bãi đỗ, 451 cơ sở y tế, 1.678 trường, 387 điểm du lịch).
- **Phản ánh**: chưa đăng nhập thì chỉ thấy lời mời đăng nhập hoặc đăng ký tài khoản công dân.
- **Tin tức**: bản tin cộng đồng và cảnh báo khẩn, lọc theo *Tất cả / Cảnh báo khẩn / Bản tin đô thị*. Dữ liệu có gắn nhãn *mô phỏng* là dữ liệu mẫu để thử.

### B2. Bản đồ và tài khoản

<div class="phone-grid" markdown>

<figure markdown>
  ![Bản đồ](../assets/screens/app-map.jpg)
  <figcaption>Bản đồ: ô điểm đi, điểm đến và các lớp dữ liệu</figcaption>
</figure>

<figure markdown>
  ![Tài khoản](../assets/screens/app-account.jpg)
  <figcaption>Tài khoản: đăng nhập hoặc đăng ký</figcaption>
</figure>

<figure markdown>
  ![Mạng lưới xe buýt](../assets/screens/app-bus.jpg)
  <figcaption>Mạng lưới xe buýt</figcaption>
</figure>

</div>

- **Bản đồ**: hai ô *Điểm đi* (mặc định là vị trí của bạn) và *Điểm đến*; hàng nút bên dưới bật các lớp Phản ánh, Không khí, Xe buýt, Đỗ xe. Chạm biểu tượng định vị để về chỗ bạn.
- **Tài khoản**: *Đăng nhập với DX-OS Citizen* mở trình duyệt đến trang đăng nhập Keycloak rồi quay về app; *Đăng ký tài khoản công dân mới* mở thẳng biểu mẫu đăng ký.

### B3. Xe buýt: tìm đường

Vào **Khám phá → Xe buýt → Tìm đường**. Điểm đi tự điền vị trí của bạn; chọn điểm đến bằng gợi ý nhanh (ví dụ *Bến xe Mỹ Đình*), gõ tên, hoặc **Chọn trên bản đồ**. Bấm **Tìm lộ trình xe buýt** để xem các phương án, ưu tiên *đi thẳng không đổi xe*.

<div class="phone-grid" markdown>

<figure markdown>
  ![Tìm đường xe buýt trên Android](../assets/screens/app-bus-pick.jpg)
  <figcaption>Chọn điểm đến và tìm lộ trình.</figcaption>
</figure>

</div>

### B4. Y tế và chỉ đường

Vào **Khám phá → Y tế**. Danh sách xếp theo khoảng cách từ vị trí của bạn. Chạm một cơ sở để xem địa chỉ, loại hình, giờ mở cửa, đường dây cấp cứu; bấm **Gọi 115** để mở trình quay số hoặc **Tìm lộ trình** để vẽ đường.

<div class="phone-grid" markdown>

<figure markdown>
  ![Danh sách y tế](../assets/screens/app-healthcare.jpg)
  <figcaption>Danh sách xếp theo khoảng cách</figcaption>
</figure>

<figure markdown>
  ![Chi tiết cơ sở](../assets/screens/app-facility-detail.jpg)
  <figcaption>Thông tin chi tiết và nút Tìm lộ trình</figcaption>
</figure>

<figure markdown>
  ![Lộ trình](../assets/screens/app-route.jpg)
  <figcaption>Lộ trình 568 m, kèm chi tiết từng bước</figcaption>
</figure>

</div>

---

## Phần C. Dành cho quản trị và lập trình viên

| Giao diện | Địa chỉ local | Dùng để |
| --- | --- | --- |
| **Web Portal** | `http://localhost:3000` | Giao diện người dùng |
| **Swagger (Domain API)** | `http://localhost:8000/api/opencity/docs` | Thử trực tiếp từng API; bấm **Authorize** để dán access token |
| **Keycloak** | `http://localhost:8081` | Quản lý người dùng, vai trò, client |

<figure markdown>
  ![Swagger của OpenCity Domain API](../assets/screens/api-swagger.jpg)
  <figcaption>Swagger: nhóm endpoint của OpenCity Domain API, nút Authorize ở góc phải.</figcaption>
</figure>

Mỗi tài khoản kiểm thử và quyền của nó nằm ở [Danh sách tài khoản](../getting-started/local-setup.md#7-danh-sach-17-tai-khoan-kiem-thu-theo-vai-tro).
