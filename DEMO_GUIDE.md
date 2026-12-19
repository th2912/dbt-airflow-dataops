# 🎬 Hướng dẫn quay video Demo & Chụp dẫn chứng

Tài liệu này dùng để hướng dẫn sinh viên quay video demo (5–10 phút) và chụp ảnh dẫn chứng cho dự án **DataOps Pipeline** (dbt + Airflow + SQL Server + GitHub Actions).

---

## 1. Mục tiêu video demo

Thể hiện pipeline chạy từ đầu đến cuối:
1. Khởi động môi trường Docker (SQL Server, Airflow, DBT).
2. Chạy DBT models theo lớp Bronze → Silver → Gold.
3. Chạy kiểm tra chất lượng dữ liệu (`dbt test`) và kiểm tra tươi mới nguồn (`dbt source freshness`).
4. Sinh tài liệu DBT (`dbt docs generate` + `dbt docs serve`).
5. Kích hoạt DAG trên Airflow UI và theo dõi thực thi.
6. Push code lên GitHub → GitHub Actions CI/CD chạy tự động.

---

## 2. Kịch bản video (khuyến nghị 5–10 phút)

| Phút | Nội dung | Màn hình cần chụp 📸 |
|------|----------|---------------------|
| 0:00–0:30 | Giới thiệu dự án, mở repo GitHub, nhìn qua cấu trúc thư mục | Trang chủ GitHub repo, VS CodeExplorer |
| 0:30–1:30 | Khởi động Docker (`docker-compose up -d`), kiểm tra container đang chạy | Terminal Docker, Docker Desktop |
| 1:30–2:30 | Cấu hình `dbt/profiles.yml`, chạy `dbt deps` + `dbt compile` | Terminal PowerShell, file profiles.yml |
| 2:30–4:00 | Chạy `dbt run` theo lớp (bronze, silver, gold), chụp log thành công | Terminal `dbt run`, output thành công |
| 4:00–5:00 | Chạy `dbt test` và `dbt source freshness`, chụp kết quả kiểm tra | Terminal `dbt test`, `dbt source freshness` |
| 5:00–6:00 | Sinh tài liệu (`dbt docs generate`, `dbt docs serve`), mở trình duyệt xem | Trình duyệt dbt docs |
| 6:00–7:30 | Mở Airflow UI (`localhost:8080`), bật DAG `dbt_dataops_pipeline`, trigger chạy, xem Graph View | Airflow UI, DAG graph, logs task |
| 7:30–8:30 | Push code mới lên GitHub, vào tab Actions xem workflow CI/CD chạy | GitHub Actions, log từng job |

## 3. Lệnh thực thi chi tiết (copy-paste vào PowerShell)

Chạy từ thư mục gốc repo: `e:\.Thang\DevOps\dbt_airflow_project`

```powershell
# ============================================================
# BƯỚC 1: Kiểm tra môi trường
# ============================================================
docker --version
git --version
python --version
dbt --version

# ============================================================
# BƯỚC 2: Khởi động Docker Compose
# ============================================================
docker-compose up -d

# Kiểm tra container đang chạy
docker-compose ps

# ============================================================
# BƯỚC 3: Cấu hình DBT profiles
# Sao chép mẫu và chỉnh sửa thông tin kết nối SQL Server
# ============================================================
Copy-Item dbt\profiles.yml.example dbt\profiles.yml
# Mở file profiles.yml và sửa user/password/server nếu cần
code dbt\profiles.yml

# ============================================================
# BƯỚC 4: Cài đặt dependencies và compile
# ============================================================
cd dbt
dbt deps
dbt compile --target dev

# ============================================================
# BƯỚC 5: Chạy DBT models theo lớp
# ============================================================
dbt run --select bronze --target dev
dbt run --select silver --target dev
dbt run --select gold --target dev

# Hoặc chạy tất cả cùng lúc
# dbt run --target dev

# ============================================================
# BƯỚC 6: Chạy kiểm tra chất lượng dữ liệu
# ============================================================
dbt test --target dev

# ============================================================
# BƯỚC 7: Kiểm tra tươi mới nguồn (source freshness)
# ============================================================
dbt source freshness --target dev

# ============================================================
# BƯỚC 8: Sinh tài liệu DBT và mở trình duyệt
# ============================================================
dbt docs generate --target dev
dbt docs serve
# Mở trình duyệt tại http://localhost:8080 (hoặc cổng dbt docs hiển thị)

# ============================================================
# BƯỚC 9: Truy cập Airflow UI
# ============================================================
# Mở trình duyệt tại http://localhost:8080
# Đăng nhập: admin / admin
# Bật DAG: dbt_dataops_pipeline, rồi trigger chạy

# ============================================================
# BƯỚC 10: Push code lên GitHub (dẫn chứng CI/CD)
# ============================================================
cd ..
git add .
git commit -m "feat: demo pipeline run and tests"
git push origin main
# Sau đó vào GitHub repo → tab Actions để xem workflow chạy
```


## 4. Checklist ảnh dẫn chứng (bắt buộc chụp)

Tạo thư mục `docs/demo_evidence/` và lưu các ảnh sau:

| # | Màn hình cần chụp | Mô tả |
|---|-------------------|-------|
| 1 | `docs/demo_evidence/01_github_repo.png` | Trang chủ GitHub repo `th2912/dbt-airflow-dataops` |
| 2 | `docs/demo_evidence/02_vscode_structure.png` | Cấu trúc thư mục trong VS Code Explorer |
| 3 | `docs/demo_evidence/03_docker_ps.png` | Terminal chạy `docker-compose ps` (các container Up) |
| 4 | `docs/demo_evidence/04_dbt_deps.png` | Terminal chạy `dbt deps` thành công |
| 5 | `docs/demo_evidence/05_dbt_compile.png` | Terminal chạy `dbt compile --target dev` thành công |
| 6 | `docs/demo_evidence/06_dbt_run_bronze.png` | `dbt run --select bronze` thành công |
| 7 | `docs/demo_evidence/07_dbt_run_silver.png` | `dbt run --select silver` thành công |
| 8 | `docs/demo_evidence/08_dbt_run_gold.png` | `dbt run --select gold` thành công |
| 9 | `docs/demo_evidence/09_dbt_test.png` | `dbt test --target dev` thành công (tất cả test pass) |
| 10 | `docs/demo_evidence/10_dbt_freshness.png` | `dbt source freshness --target dev` |
| 11 | `docs/demo_evidence/11_dbt_docs_browser.png` | Trình duyệt mở dbt docs (overview / lineage) |
| 12 | `docs/demo_evidence/12_airflow_dags.png` | Airflow UI danh sách DAG, `dbt_dataops_pipeline` đang Active |
| 13 | `docs/demo_evidence/13_airflow_graph.png` | Airflow Graph View của DAG (task dependencies) |
| 14 | `docs/demo_evidence/14_airflow_logs.png` | Log của một task (ví dụ dbt_run_bronze) thành công |
| 15 | `docs/demo_evidence/15_github_actions_ci.png` | GitHub Actions tab, workflow `ci.yml` chạy (xanh hoặc đang chạy) |
| 16 | `docs/demo_evidence/16_github_actions_cd.png` | GitHub Actions tab, workflow `deploy.yml` chạy trên merge |
| 17 | `docs/demo_evidence/17_git_log.png` | Terminal `git log --oneline -10` (lịch sử commit) |


## 5. Mẹo quay video tốt

1. **Dùng phần mềm quay miễn phí:** OBS Studio, ShareX, hoặc Camtasia.
2. **Nói rõ và chạy lệnh chậm:** Nói trước khi gõ từng lệnh, rồi chờ terminal hiển thị kết quả trước khi sang bước khác.
3. **Phong to phím nherein:** Khi gõ lệnh trong terminal, hãy để kích thước font lớn để người xem đọc được.
4. **Chụp ảnh kèm video:** Video dùng để thuyết trình, ảnh dùng để nộp làm dẫn chứng (giảng viên có thể yêu cầu ảnh).
5. **Tóm tắt contribution:** Vì bạn làm một mình, hãy nói rõ: *"Mình làm toàn bộ dự án một mình: thiết kế mô hình DBT, viết kiểm tra, cấu hình Airflow DAG, xây dựng CI/CD GitHub Actions và tài liệu."*
6. **Xuất video định dạng MP4, độ phân giải 1080p, dưới 100 MB nếu có thể.**

## 6. Lỗi thường gặp và cách khắc phục

| Lỗi | Nguyên nhân | Cách khắc phục |
|-----|-------------|----------------|
| `docker-compose` không nhận lệnh | Docker Desktop chưa bật | Mở Docker Desktop, chờ biểu tượng xanh, thử lại |
| `dbt` không tìm thấy | Chưa cài hoặc chưa vào thư mục `dbt` | `cd dbt`, rồi `pip install dbt-core dbt-sqlserver` |
| Kết nối SQL Server thất bại | `profiles.yml` sai server/user/pass | Sửa `dbt/profiles.yml`, đảm bảo SQL Server container đang chạy |
| Airflow UI không mở | Container airflow chưa khởi động xong | Chờ 1–2 phút, rồi truy cập lại `localhost:8080` |
| GitHub Actions không chạy | Repo chưa push hoặc nhánh không khớp | Đảm bảo push vào `main` hoặc `develop`, vào tab Actions xem |
| `dbt test` thất bại | Dữ liệu nguồn không thỏa mãn kiểm tra | Kiểm tra dữ liệu AdventureWorks đã restore đúng chưa |

## 7. Nộp bài

Sau khi quay xong:
1. Commit và push ảnh dẫn chứng vào `docs/demo_evidence/`.
2. Nén video thành file `.mp4`.
3. Nộp link GitHub repo + file video (hoặc link Google Drive/YouTube unlisted) theo yêu cầu giảng viên.

---

**Tác giả:** Sinh viên cuối năm – Data Engineering / DataOps  
**Repo:** https://github.com/th2912/dbt-airflow-dataops

| 8:30–10:00 | Tóm tắt thành tựu, đóng góp cá nhân, kết thúc video | README.md, git log |
