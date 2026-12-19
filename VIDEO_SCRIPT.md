# 🎬 Video Script - Quay demo DataOps Pipeline (từ đầu đến cuối)

File này là script chi tiết để bạn quay video demo dự án **DataOps Pipeline** (DBT + Airflow + SQL Server + GitHub Actions). Làm đúng từng bước, chụp ảnh tại các điểm đánh dấu 📸.

**Thư mục làm việc:** `E:\.Thang\DevOps\dbt_airflow_project`  
**Repo:** https://github.com/th2912/dbt-airflow-dataops  
**Thời gian đề xuất:** 12–15 phút

---

## PHẦN 1: MỞ REPO VÀ GIỚI THIỆU (0:00 – 0:45)

| Bước | Hành động | Lệnh gõ / Trang truy cập | Ảnh chụp 📸 |
|------|-----------|-------------------------|-------------|
| 1 | Mở PowerShell, đến thư mục dự án | `cd 'E:\.Thang\DevOps\dbt_airflow_project'` | — |
| 2 | Mở VS Code xem cấu trúc thư mục | `code .` | `01_vscode_structure.png` |
| 3 | Mở trình duyệt, vào GitHub repo | `start https://github.com/th2912/dbt-airflow-dataops` | `02_github_repo.png` |

## PHẦN 2: KHỞI ĐỘNG DOCKER (0:45 – 2:00)

| Bước | Hành động | Lệnh gõ / Trang truy cập | Ảnh chụp 📸 |
|------|-----------|-------------------------|-------------|
| 5 | Kiểm tra Docker đã bật | `docker --version` | — |
| 6 | Khởi động toàn bộ dịch vụ (SQL Server, Postgres, Airflow, DBT) | `docker-compose up -d` | — |
| 7 | Xem trạng thái container | `docker-compose ps` | `03_docker_ps.png` |
| 8 | (Nếu có Docker Desktop) Mở Docker Desktop xem container đang chạy | Mở Docker Desktop | — |
| 9 | Nói: "Tất cả các dịch vụ SQL Server, Airflow, PostgreSQL, DBT đã chạy trong Docker" | — | — |

**Lưu ý:** Nếu chưa restore AdventureWorks 2014 vào SQL Server, hãy làm bước này trước khi chạy dbt.


## PHẦN 3: CẤU HÌNH DBT PROFILES (2:00 – 3:00)

| Bước | Hành động | Lệnh gõ / Trang truy cập | Ảnh chụp 📸 |
|------|-----------|-------------------------|-------------|
| 10 | Vào thư mục dbt | `cd dbt` | — |
| 11 | Sao chép file mẫu profiles | `Copy-Item dbt\profiles.yml.example dbt\profiles.yml` | — |
| 12 | Mở file profiles.yml để chỉnh sửa (nếu cần) | `code profiles.yml` | — |
| 13 | Nói: "Mình cấu hình kết nối DBT đến SQL Server AdventureWorks2014, có hai môi trường dev và prod" | — | — |

## PHẦN 4: CÀI ĐẶT & COMPILE DBT (3:00 – 4:00)

| Bước | Hành động | Lệnh gõ / Trang truy cập | Ảnh chụp 📸 |
|------|-----------|-------------------------|-------------|
| 14 | Cài đặt dependencies DBT | `dbt deps` | `04_dbt_deps.png` |
| 15 | Kiểm tra mọi model compile được không | `dbt compile --target dev` | `05_dbt_compile.png` |
| 16 | Nói: "dbt compile thành công, nghĩa là tất cả các mô hình SQL đều chính xác cú pháp" | — | — |


## PHẦN 5: CHẠY DBT MODELS THEO LỚP (4:00 – 6:00)

| Bước | Hành động | Lệnh gõ / Trang truy cập | Ảnh chụp 📸 |
|------|-----------|-------------------------|-------------|
| 17 | Chạy lớp Bronze (raw ingestion) | `dbt run --select bronze --target dev` | `06_dbt_run_bronze.png` |
| 18 | Chạy lớp Silver (business transformation) | `dbt run --select silver --target dev` | `07_dbt_run_silver.png` |
| 19 | Chạy lớp Gold (analytics marts) | `dbt run --select gold --target dev` | `08_dbt_run_gold.png` |
| 20 | Nói: "Ba lớp Bronze → Silver → Gold đã chạy thành công, dữ liệu đã được biến đổi và lưu vào SQL Server" | — | — |

## PHẦN 6: KIỂM TRA CHẤT LƯỢNG DỮ LIỆU (6:00 – 7:30)

| Bước | Hành động | Lệnh gõ / Trang truy cập | Ảnh chụp 📸 |
|------|-----------|-------------------------|-------------|
| 21 | Chạy toàn bộ kiểm tra dữ liệu | `dbt test --target dev` | `09_dbt_test.png` |
| 22 | Kiểm tra tươi mới nguồn (source freshness) | `dbt source freshness --target dev` | `10_dbt_freshness.png` |
| 23 | Nói: "Tất cả schema tests và custom tests đều pass, dữ liệu nguồn được kiểm tra tươi mới" | — | — |

## PHẦN 7: SINH TÀI LIỆU DBT DOCS (7:30 – 8:30)

| Bước | Hành động | Lệnh gõ / Trang truy cập | Ảnh chụp 📸 |
|------|-----------|-------------------------|-------------|
| 24 | Sinh tài liệu DBT | `dbt docs generate --target dev` | — |
| 25 | Khởi động server xem docs | `dbt docs serve` | — |
| 26 | Mở trình duyệt xem docs | `start http://localhost:8080` (hoặc cổng dbt docs hiển thị) | `11_dbt_docs_browser.png` |
| 27 | Nói: "dbt docs generate tạo ra tài liệu mô hình và lineage, có thể xem trên trình duyệt" | — | — |


## PHẦN 8: AIRFLOW ORCHESTRATION (8:30 – 10:30)

| Bước | Hành động | Lệnh gõ / Trang truy cập | Ảnh chụp 📸 |
|------|-----------|-------------------------|-------------|
| 28 | Mở trình duyệt Airflow UI | `start http://localhost:8080` | — |
| 29 | Đăng nhập: `admin` / `admin` | — | — |
| 30 | Tìm DAG `dbt_dataops_pipeline`, bật công tắc (toggle on) | Airflow UI | `12_airflow_dags.png` |
| 31 | Nhấn nút **Trigger DAG** để chạy pipeline | Airflow UI | — |
| 32 | Xem **Graph View** để thấy task dependencies | Airflow UI → Graph View | `13_airflow_graph.png` |
| 33 | Xem log của task (ví dụ `dbt_run_bronze`) thành công | Airflow UI → Task Instance → Log | `14_airflow_logs.png` |
| 34 | Nói: "Airflow điều phối DBT theo thứ tự Bronze → Silver → Gold, có retry và thông báo khi thất bại" | — | — |

## PHẦN 9: GITHUB ACTIONS CI/CD (10:30 – 12:00)

| Bước | Hành động | Lệnh gõ / Trang truy cập | Ảnh chụp 📸 |
|------|-----------|-------------------------|-------------|
| 35 | Quay lại terminal PowerShell (thoát thư mục dbt) | `cd ..` | — |
| 36 | Commit thay đổi demo | `git add .` | — |
| 37 | Commit | `git commit -m "feat: demo pipeline run and tests"` | — |
| 38 | Push lên GitHub | `git push origin main` | — |
| 39 | Mở GitHub repo → tab **Actions** | `start https://github.com/th2912/dbt-airflow-dataops/actions` | `15_github_actions_ci.png` |
| 40 | Xem workflow `ci.yml` và `deploy.yml` đang chạy | GitHub Actions UI | `16_github_actions_cd.png` |
| 41 | Nói: "Khi push code, GitHub Actions tự động chạy CI (compile, test, lint) và CD (deploy lên dev/prod)" | — | — |

## PHẦN 10: KẾT THÚC (12:00 – 13:00)

| Bước | Hành động | Lệnh gõ / Trang truy cập | Ảnh chụp 📸 |
|------|-----------|-------------------------|-------------|
| 42 | Xem lịch sử commit | `git log --oneline -10` | `17_git_log.png` |
| 43 | Mở README.md tóm tắt thành tựu | `code README.md` | — |
| 44 | Nói tóm tắt: "Mình đã hoàn thành toàn bộ dự án DataOps một mình: DBT models 3 lớp, kiểm tra tự động, Airflow DAG, CI/CD GitHub Actions và tài liệu đầy đủ" | — | — |
| 45 | Dừng quay video | — | — |


---

## 📋 DANH SÁCH LỆNH COPY-PASTE (PowerShell)

Bạn có thể copy toàn bộ khối này vào PowerShell lần lượt (chạy từng dòng):

```powershell
# ===== PHẦN 1 & 2: Mở thư mục và khởi động Docker =====
cd 'E:\.Thang\DevOps\dbt_airflow_project'
code .
docker --version
docker-compose up -d
docker-compose ps

# ===== PHẦN 3: Cấu hình DBT =====
cd dbt
Copy-Item dbt\profiles.yml.example dbt\profiles.yml
code profiles.yml

# ===== PHẦN 4: Compile =====
dbt deps
dbt compile --target dev

# ===== PHẦN 5: Chạy models =====
dbt run --select bronze --target dev
dbt run --select silver --target dev
dbt run --select gold --target dev

# ===== PHẦN 6: Kiểm tra =====
dbt test --target dev
dbt source freshness --target dev

# ===== PHẦN 7: DBT Docs =====
dbt docs generate --target dev
dbt docs serve

# ===== PHẦN 9: Push GitHub (sau khi thoát dbt docs serve bằng Ctrl+C) =====
cd ..
git add .
git commit -m "feat: demo pipeline run and tests"
git push origin main
```

---

## 🖥 TRANG / ỨNG DỤNG CẦN MỞ TRONG VIDEO

| Mục đích | Đường dẫn / Ứng dụng | Tài khoản |
|----------|---------------------|-----------|
| GitHub Repository | https://github.com/th2912/dbt-airflow-dataops | — |
| VS Code | `code .` | — |
| Docker Desktop | Mở ứng dụng Docker Desktop | — |
| Airflow UI | http://localhost:8080 | admin / admin |
| DBT Docs | http://localhost:8080 (hoặc cổng dbt docs hiển thị) | — |
| GitHub Actions | https://github.com/th2912/dbt-airflow-dataops/actions | — |

---

## ⚠️ LƯU Ý QUAN TRỌNG KHI QUAY

1. **Restore AdventureWorks 2014:** Trước khi chạy `dbt run`, hãy đảm bảo cơ sở dữ liệu AdventureWorks 2014 đã được restore vào SQL Server (file backup trong `sqlserver/backup/`).
2. **Profiles.yml:** File `dbt/profiles.yml` chứa mật khẩu, đã được `.gitignore` (không commit). Trên máy local, sao chép từ `profiles.yml.example` và điền thông tin của bạn.
3. **PowerShell:** Không dùng `&&` để nối lệnh, hãy chạy từng dòng riêng lẻ.
4. **Chụp ảnh:** Chụp ảnh ngay sau khi mỗi lệnh hiển thị kết quả thành công, lưu vào thư mục `docs/demo_evidence/`.
5. **Nói rõ contribution:** Vì bạn làm một mình, hãy nhấn mạnh: *"Mình thiết kế toàn bộ mô hình DBT (Bronze/Silver/Gold), viết kiểm tra tự động, cấu hình Airflow DAG, xây dựng CI/CD GitHub Actions và viết tài liệu."*

---

**Tác giả:** Sinh viên cuối năm – Data Engineering / DataOps  
**Repo:** https://github.com/th2912/dbt-airflow-dataops

| 4 | Nói giới thiệu: "Đây là dự án DataOps, mình làm một mình, sử dụng SQL Server + DBT + Airflow + GitHub Actions" | — | — |
