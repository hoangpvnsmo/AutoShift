# Baseline trước refactor

Commit đối chứng: `fe83cce`. Môi trường Windows, Python project venv, OR-Tools CP-SAT; dữ liệu khảo sát là bản sao online SQLite, không dùng CSDL thật để chạy thử.

## Kiểm thử đã chạy

| Kiểm tra | Kết quả |
|---|---|
| Backend/Solver/Validator | 547 PASS, 0 FAIL, 0 SKIP; 471,253 giây test, 472,93 giây cả runner |
| Vue/Vitest | 20 PASS trong 8 file |
| TypeScript | `vue-tsc --noEmit` qua |
| SQLite integrity | `ok` |
| SQLite foreign keys | 0 lỗi |
| Con trỏ V0 kép | 0 sai khác trong dữ liệu khảo sát |

Không diễn giải một lượt PASS là chứng minh tất định: test CASCADE đếm số ô đã từng lỗi trên chính baseline `abbf7fc` và các lượt trước. Các log trước được giữ nguyên; không sửa assertion để làm xanh.

## API trên cùng bản sao dữ liệu

3 lượt/request, báo median; số query tính bằng SQLAlchemy event trong request, không gồm bootstrap. Đây là baseline trong môi trường thử, không phải cam kết SLA.

| API | Median ms | Query |
|---|---:|---:|
| Month calendar | 16,03 | 26 |
| Business V0 calendar | 112,29 | 98 |
| Business year | 509,94 | 328 |
| Work-credit year | 76,15 | 103 |
| ADMIN permissions | 120,24 | 156 |
| Jobs | 65,96 | 2 |

Raw sample, status và kích thước response: `artifacts/refactor/api-before.json`. Dữ liệu nằm trong `before_refactor.db`; revision tại thời điểm chụp là 92. Không đưa tên người/lưới lịch thật vào tài liệu Git.

## Solver và bundle

Đối chứng dùng script benchmark cùng source baseline và source sau refactor, fixture/seed/budget giống nhau. `scripts/benchmark_business.py` chạy 12 tháng năm nhuận với đăng ký cố định, REPAIR một đăng ký và đổi V2 trên CSDL tạm; log/vector lưu trong `solver-before.json`. Các benchmark mở rộng phải ghi seed, số worker, time limit, status, hard violations và objective thực tế; không lấy UUID hay số ô ngẫu nhiên làm tiêu chí duy nhất.

Bundle trước: JS 1.187.202 byte, CSS 392.695 byte. So sánh sau phải dùng cùng chế độ production build.

## Lệnh tái lập baseline

```powershell
python -X utf8 scripts/run_tests.py
python -X utf8 scripts/benchmark_business.py --root <checkout-baseline> --output <solver-before.json>
cd frontend
npm test
npm run build
```

Danh mục module/schema/cycle: `inventory-before.json`. Các phép đo sau refactor sẽ được lưu riêng, không ghi đè các số đo baseline.

## Đối chứng cuối

Giữ nguyên các số đo ban đầu phía trên. Lượt so sánh cuối dùng 5 request/API ở cả hai checkout, cùng online backup; kết quả nằm trong `api-before-final.json`/`api-after-final.json` và bảng FINAL_REPORT. Chạy Solver 3 lần/case, seed 2027, 1 worker, 3 giây; kiểm thêm SHA mô hình CP cho 9 case. Không diễn giải 9 vector giống nhau thành bằng chứng tối ưu toàn cục cho mọi tầng sau.
