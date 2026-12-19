# Öğrenci Başarı Tahmin Sistemi

## Projenin Amacı

Bu projede öğrencilerin çalışma süreleri, devamsızlık
bilgileri ve sınav notları kullanılarak başarı
durumlarının makine öğrenmesi ile tahmin edilmesi
amaçlanmıştır.

## Kullanılan Teknolojiler

- Python 3.13
- PostgreSQL 16
- Flask
- Scikit-learn
- Pandas
- HTML, CSS ve JavaScript
- Docker
- Postman

## Veri Seti

UCI Student Performance veri seti kullanılmıştır.
Veritabanında 395 öğrenci kaydı bulunmaktadır.

## Makine Öğrenmesi Modeli

Random Forest sınıflandırma algoritması kullanılmıştır.
Verilerin %80'i eğitim, %20'si test için ayrılmıştır.

## Model Performansı

| Metrik | Sonuç |
|---|---|
| Accuracy | %86,08 |
| Precision | %93,75 |
| Recall | %84,91 |
| F1 Score | %89,11 |

## Veritabanı

- students: Öğrenci bilgileri
- predictions: Tahmin sonuçları

İki tablo arasında bire çok ilişki bulunmaktadır.

## API Endpointleri

- GET / : Ana sayfa
- GET /predictions : Tahminleri listeleme
- POST /predict : Yeni tahmin oluşturma

## Docker

Uygulama ve PostgreSQL veritabanı ayrı Docker
konteynerlerinde çalışmaktadır.

- student-app
- student-db
- student-network

## Web Arayüzü

Kullanıcı öğrenci numarası girerek başarı tahmini
yapabilir ve geçmiş tahminleri görüntüleyebilir.

Uygulama adresi: http://127.0.0.1:5000

## Veri Seti Kaynağı

https://archive.ics.uci.edu/dataset/320/student+performance

## Kurulum ve Çalıştırma

Projenin çalıştırılması için Docker Desktop gereklidir.

### 1. Docker ağını oluşturma

```bash
docker network create student-network
```

### 2. PostgreSQL konteynerini oluşturma

```bash
docker run -d --name student-db --network student-network -e POSTGRES_USER=student -e POSTGRES_PASSWORD=YOUR_PASSWORD -e POSTGRES_DB=studentdb -p 127.0.0.1:5433:5432 -v student-data:/var/lib/postgresql/data postgres:16
```

### 3. Veritabanı tablolarını oluşturma

PostgreSQL hazır olduktan sonra:

```bash
docker cp schema.sql student-db:/schema.sql
docker exec student-db psql -U student -d studentdb -f /schema.sql
```

### 4. Docker imajını oluşturma

```bash
docker build -t student-success-app .
```

### 5. Veri setini aktarma

```bash
docker run --rm --network student-network -e DB_HOST=student-db -e DB_PORT=5432 -e DB_PASSWORD=YOUR_PASSWORD student-success-app python import_data.py
```

### 6. Uygulamayı çalıştırma

```bash
docker run -d --name student-app --network student-network -p 127.0.0.1:5000:5000 -e DB_HOST=student-db -e DB_PORT=5432 -e DB_PASSWORD=YOUR_PASSWORD student-success-app
```

### 7. Web sitesini açma

http://127.0.0.1:5000

Not: YOUR_PASSWORD yerine belirlenen veritabanı
şifresi yazılmalıdır.
## Modeli Yeniden Eğitme

Uygulama konteyneri çalışırken aşağıdaki komutlar
ile model yeniden eğitilebilir.

```bash
docker exec student-app python train_model.py
docker restart student-app
```

Eğitim sonucunda model performans değerleri
terminalde gösterilir ve tahminler PostgreSQL
veritabanına kaydedilir.