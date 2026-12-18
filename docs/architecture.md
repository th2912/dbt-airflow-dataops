# Kiến trúc hệ thống DataOps Pipeline

## 1. Tổng quan dữ liệu luồng (Data Flow)

Dự án triển khai Pipeline dữ liệu kiểu **Medallion Architecture** (Bronze → Silver → Gold) trên SQL Server AdventureWorks 2014, điều phối bởi Apache Airflow và tự động hóa bằng GitHub Actions CI/CD.

```mermaid
flowchart TD
    %% Nguồn dữ liệu
    SQLServer[("SQL Server<br/>AdventureWorks 2014<br/>dbo schema")]
    
    %% DBT Bronze
    B1[dbt Bronze: brnz_sales_orders<br/>view]
    B2[dbt Bronze: brnz_customers<br/>view]
    B3[dbt Bronze: brnz_products<br/>view]
    
    %% DBT Silver
    S1[dbt Silver: slvr_sales_orders<br/>table]
    S2[dbt Silver: slvr_customers<br/>table]
    S3[dbt Silver: slvr_products<br/>table]
    
    %% DBT Gold
    G1[dbt Gold: gld_sales_summary<br/>table]
    G2[dbt Gold: gld_customer_metrics<br/>table]
    G3[dbt Gold: gld_product_performance<br/>table]
    
    %% Orchestration & CI/CD
    Airflow[Apache Airflow<br/>DAG: dbt_dataops_pipeline<br/>schedule @daily]
    GH[GitHub Actions<br/>CI: ci.yml<br/>CD: deploy.yml]
    
    %% External
    Dev[Developer<br/>Git feature branch]
    
    %% Luồng
    SQLServer -->|source()| B1
    SQLServer -->|source()| B2
    SQLServer -->|source()| B3
    
    B1 & B2 & B3 -->|ref()| S1
    B1 & B2 & B3 -->|ref()| S2
    B1 & B3 -->|ref()| S3
    
    S1 & S2 -->|ref()| G1
    S1 & S2 -->|ref()| G2
    S1 & S3 -->|ref()| G3
    
    Dev -->|push / PR| GH
    GH -->|CI: compile + test| Airflow
    GH -->|CD: dbt run/test --target| SQLServer
    
    Airflow -->|BashOperator dbt run/test| SQLServer
    
    %% Styling
    classDef source fill:#e1f5fe,stroke:#01579b,stroke-width:2px
    classDef bronze fill:#fff3e0,stroke:#e65100,stroke-width:2px
    classDef silver fill:#e8f5e9,stroke:#1b5e20,stroke-width:2px
    classDef gold fill:#f3e5f5,stroke:#4a148c,stroke-width:2px
    classDef tool fill:#fce4ec,stroke:#880e4f,stroke-width:2px
    
    class SQLServer source
    class B1,B2,B3 bronze
    class S1,S2,S3 silver
    class G1,G2,G3 gold
    class Airflow,GH tool
```

## 2. Thành phần kỹ thuật

| Thành phần | Công nghệ | Vai trò |
|------------|-----------|---------|
| Nguồn dữ liệu | SQL Server (AdventureWorks 2014) | Lưu trữ dữ liệu thô bán hàng |
| Orchestration | Apache Airflow | Lên lịch, điều phối, xử lý lỗi, retry |
| Transformation | DBT (Data Build Tool) | Xây dựng mô hình Bronze/Silver/Gold |
| Metadata DB | PostgreSQL | Lưu metadata của Airflow |
| Containerization | Docker & Docker Compose | Đóng gói tất cả dịch vụ |
| CI/CD | GitHub Actions | Kiểm tra PR, tự động triển khai khi merge |
| Version control | Git & GitHub | Quản lý mã nguồn, nhánh main/develop/feature |

## 3. Các lớp mô hình DBT (Medallion)

### Bronze Layer (Raw ingestion)
- **brnz_sales_orders**: Kết hợp SalesOrderHeader + SalesOrderDetail
- **brnz_customers**: Kết hợp Customer + Person
- **brnz_products**: Kết hợp Product + ProductSubcategory
- Chất liệu: `view`, schema `bronze`
- Có kiểm tra tươi mới nguồn (source freshness)

### Silver Layer (Business transformation)
- **slvr_sales_orders**: Làm sạch, tính toán gross_amount, order_channel, lọc dữ liệu hợp lệ
- **slvr_customers**: Chuẩn hóa tên, full_name
- **slvr_products**: Chuẩn hóa màu sắc, cỡ, is_discontinued
- Chất liệu: `table`, schema `silver`

### Gold Layer (Analytics-ready)
- **gld_sales_summary**: Tóm tắt doanh thu theo ngày
- **gld_customer_metrics**: Chỉ số KPI theo khách hàng
- **gld_product_performance**: Hiệu suất và lợi nhuận theo sản phẩm
- Chất liệu: `table`, schema `gold`, có index để tối ưu truy vấn

## 4. Luồng vận hành (Pipeline Execution)

1. **Airflow Scheduler** kích hoạt DAG `dbt_dataops_pipeline` theo lịch `@daily`.
2. **Bronze**: `dbt run --select bronze` → `dbt test --select bronze`.
3. **Silver**: `dbt run --select silver` → `dbt test --select silver` (chạy sau Bronze thành công).
4. **Gold**: `dbt run --select gold` → `dbt test --select gold` (chạy sau Silver thành công).
5. **Freshness**: `dbt source freshness` chạy song song để kiểm tra dữ liệu nguồn có mới hay không.
6. Thất bại bất kỳ bước nào → kích hoạt thông báo lỗi.

## 5. CI/CD Pipeline (GitHub Actions)

```
┌─────────────┐      ┌──────────────────┐      ┌─────────────────┐
│  Developer  │      │      CI (ci.yml) │      │     CD (deploy.yml)    │
│  feature    │─────▶│  PR opened       │─────▶│  Merge to       │
│  branch     │      │  compile + test  │      │  develop/main   │
└─────────────┘      │  lint (py/sql)   │      │  dbt deps       │
                     │  PR validation   │      │  dbt run --target│
                     └──────────────────┘      │  dbt test --target│
                                                │  notify + logs   │
                                                └─────────────────┘
```

## 6. Môi trường triển khai

| Môi trường | Nhánh Git | Target DBT | Kích hoạt |
|------------|-----------|------------|-----------|
| Development | `develop` | `dev` | Push vào develop |
| Production | `main` | `prod` | Push vào main |
