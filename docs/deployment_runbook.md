# Deployment Runbook - DataOps Pipeline

Tài liệu hướng dẫn triển khai và vận hành pipeline DataOps qua GitHub Actions CI/CD.

## 1. Mục đích

Runbook này ghi lại quy trình triển khai (deployment) tự động của pipeline DBT khi code được hợp nhất vào nhánh `develop` (môi trường dev) hoặc `main` (môi trường prod).

## 2. Cấu trúc nhánh (GitFlow đơn giản)

| Nhánh | Mục đích | Môi trường DBT target |
|-------|----------|----------------------|
| `main` | Production (ổn định) | `prod` |
| `develop` | Integration (dev) | `dev` |
| `feature/<tên>` | Phát triển tính năng mới | - (chạy CI trên PR) |

Quy tắc commit: Conventional Commits (`feat:`, `fix:`, `docs:`, `test:`, `chore:`, `ci:`, `build:`).

## 3. CI Pipeline (ci.yml) - Chạy trên Pull Request

Kích hoạt khi mở PR nhắm vào `develop` hoặc `main`.

Công việc:
1. **validate-pr**: Kiểm tra tiêu đề PR theo Conventional Commits, kích thước file (<50 MB), xung đột hợp nhất.
2. **dbt-compile**: `dbt deps` + `dbt compile --target dev` (đảm bảo mọi model compile được).
3. **dbt-test**: `dbt test --target dev` (chạy kiểm tra chất lượng dữ liệu).
4. **python-lint**: `flake8` + `black` cho Airflow DAGs.
5. **sql-lint**: `sqlfluff` cho các file SQL.
6. **dbt-docs**: `dbt docs generate` và lưu artifact.

## 4. CD Pipeline (deploy.yml) - Chạy khi merge

Kích hoạt khi push vào `develop` hoặc `main`.

### Quy trình triển khai

```text
Push develop/main
    ↓
Xác định môi trường (dev vs prod) + target DBT
    ↓
Pre-deployment validation: dbt deps + dbt compile --target
    ↓
dbt run --target        (chạy các mô hình biến đổi)
    ↓
dbt test --target       (chạy kiểm tra chất lượng dữ liệu)
    ↓
Post-deployment health check
    ↓
dbt docs generate
    ↓
Thông báo kết quả + lưu log triển khai
```

### Môi trường và target

| Nhánh | Môi trường | Target DBT | Thông báo |
|-------|------------|------------|-----------|
| `develop` | Development | `dev` | Triển khai dev |
| `main` | Production | `prod` | Triển khai prod |

## 5. Rollback (hoàn tác)

Nếu triển khai bị thất bại (dbt run hoặc dbt test lỗi):

1. GitHub Actions sẽ báo trạng thái **failure** và lưu log vào artifact `deployment-logs-<env>`.
2. Xem log lỗi trong tab **Actions** của repository.
3. Sửa lỗi trên nhánh feature, mở PR mới, merge lại vào `develop`/`main`.
4. (Tùy chọn) Một phiên bản rollback có thể được thực hiện bằng cách revert commit gây lỗi và merge lại, workflow sẽ tự động chạy lại.

## 6. Theo dõi và thông báo

- Mỗi lần triển khai, GitHub Actions ghi log vào thư mục `deployment-logs/` và tải lên dưới dạng artifact (lưu 30 ngày).
- Trạng thái thành công/thất bại hiển thị rõ trên trang **Actions** của repository.
- Có thể thêm badge trạng thái vào `README.md` (xem phần 8).

## 7. Mẹo khắc phục sự cố (Troubleshooting)

| Lỗi thường gặp | Nguyên nhân可能 | Cách khắc phục |
|----------------|------------------|----------------|
| `dbt compile` lỗi | Lỗi cú pháp SQL / thiếu dependency | Kiểm tra lại model SQL, chạy `dbt deps` |
| `dbt test` lỗi | Dữ liệu không thỏa mãn kiểm tra (not_null, unique, relationships) | Kiểm tra dữ liệu nguồn SQL Server, điều chỉnh model hoặc kiểm tra |
| Kết nối SQL Server thất bại | Thiếu secrets / sai thông tin kết nối | Kiểm tra `dbt/profiles.yml` và secrets GitHub |
| Workflow không chạy | Nhánh không khớp `on.push.branches` | Đảm bảo push vào `develop` hoặc `main` |

## 8. Deployment Status Badge (tùy chọn)

Thêm badge vào `README.md` để hiển thị trạng thái triển khai:

```markdown
![CD Deploy](https://github.com/th2912/dbt-airflow-dataops/actions/workflows/deploy.yml/badge.svg)
![CI Pipeline](https://github.com/th2912/dbt-airflow-dataops/actions/workflows/ci.yml/badge.svg)
```

## 9. Lịch sử triển khai

Lịch sử triển khai được ghi lại trong các artifact `deployment-logs-dev` và `deployment-logs-prod` trên GitHub Actions, lưu trong 30 ngày. Mỗi bản log chứa:
- Trạng thái (success/failure)
- Môi trường và target DBT
- Commit ID và tác giả
- Run ID và đường dẫn xem chi tiết trên GitHub Actions
