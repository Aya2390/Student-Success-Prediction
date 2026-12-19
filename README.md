
# Öğrenci Başarı Sistemi

## Projenin Amacı

Bu proje, öğrencilerin akademik başarı durumlarını değerlendirmek
amacıyla geliştirilmiştir. Sistem iki temel bölümden oluşmaktadır:

- Başarı Tahmini
- Ders Başarı Hesaplama

Başarı tahmini bölümünde geçmiş öğrenci verileri kullanılarak
makine öğrenmesi ile başarı tahmini yapılmaktadır.

Ders başarı hesaplama bölümünde ise kullanıcılar kendi ders
notlarını ve geçme koşullarını girerek başarı durumlarını
hesaplayabilmektedir.

## Kullanılan Teknolojiler

- Python 3.13
- PostgreSQL 16
- Flask
- Scikit-learn
- Pandas
- HTML, CSS ve JavaScript
- Docker
- Postman
- PlantUML
- Git ve GitHub

## Sistem Özellikleri

### 1. Başarı Tahmini

- Öğrenci numarası ile başarı tahmini
- Random Forest sınıflandırma algoritması
- PostgreSQL üzerinden öğrenci bilgilerinin okunması
- Tahmin sonuçlarının veritabanına kaydedilmesi
- Geçmiş tahminlerin görüntülenmesi
- Model performans değerlerinin gösterilmesi

### 2. Ders Başarı Hesaplama

- Vize ve final notlarının girilmesi
- İsteğe bağlı quiz, proje ve laboratuvar notları
- Not ağırlıklarının belirlenmesi
- Ağırlıklı ortalama hesaplama
- Harf notu hesaplama
- Harf notu sınırlarının düzenlenmesi
- Geçmek için gereken minimum final notunun hesaplanması
- Zorunlu minimum final şartının kontrol edilmesi
- Devamsızlık sınırının kontrol edilmesi
- Hesaplama sonuçlarının veritabanına kaydedilmesi
- Geçmiş hesaplamaların görüntülenmesi
- Hatalı veri girişlerinin kontrol edilmesi

Ders başarı hesaplama bölümü matematiksel hesaplamalara
dayanmaktadır ve makine öğrenmesi kullanmamaktadır.

## Veri Seti

UCI Student Performance veri setinin matematik dersi
verileri kullanılmıştır.

Veritabanında 395 öğrenci kaydı bulunmaktadır.

Modelde kullanılan özellikler:

- Çalışma süresi
- Devamsızlık sayısı
- Birinci dönem notu
- İkinci dönem notu

Final notu, başarı durumunun belirlenmesinde hedef değişken
olarak kullanılmıştır. Final notu 10 ve üzeri olan öğrenciler
başarılı olarak sınıflandırılmıştır.

Veriler PostgreSQL veritabanına aktarıldıktan sonra
model eğitimi için doğrudan veritabanından okunmaktadır.

## Makine Öğrenmesi Modeli

Random Forest sınıflandırma algoritması kullanılmıştır.

- Toplam veri: 395
- Eğitim verisi: 316
- Test verisi: 79
- Eğitim oranı: %80
- Test oranı: %20
- Karar ağacı sayısı: 100
- Random state: 42

Eğitilen model model.pkl dosyasında saklanmaktadır.

## Model Performansı

| Metrik | Sonuç |
|---|---|
| Accuracy | %86,08 |
| Precision | %93,75 |
| Recall | %84,91 |
| F1 Score | %89,11 |

Bu değerler ayrılan test veri seti üzerinden elde edilmiştir.

## Veritabanı Tasarımı

Sistemde üç PostgreSQL tablosu bulunmaktadır.

| Tablo | Açıklama |
|---|---|
| students | Öğrenci bilgilerini saklar. |
| predictions | Makine öğrenmesi tahminlerini saklar. |
| course_analyses | Ders başarı hesaplamalarını saklar. |

students ve predictions tabloları arasında bire çok
(1:N) ilişkisi bulunmaktadır.

course_analyses tablosu bağımsızdır. Kullanıcıların ders
başarı hesaplaması yapabilmesi için veri setinde kayıtlı
bir öğrenci olması gerekmemektedir.

## Sistem Mimarisi

![Sistem Mimarisi](diagrams/architecture.png)

## İş Akışı Diyagramı

![İş Akışı](diagrams/workflow.png)

## ER Diyagramı

![ER Diyagramı](diagrams/er_diagram.png)

## API Endpointleri

| Metot | Endpoint | Açıklama |
|---|---|---|
| GET | / | Ana sayfa |
| POST | /predict | Başarı tahmini oluşturma |
| GET | /predictions | Tahminleri listeleme |
| GET | /course-analysis | Ders hesaplama sayfası |
| POST | /course-analysis | Ders başarı hesaplaması oluşturma |
| GET | /course-analyses | Ders hesaplamalarını listeleme |

### Başarı Tahmini Örnek İstek

POST /predict

```json
{
    "student_id": 7
}
```

### Ders Başarı Hesaplama Örnek İstek

POST /course-analysis

```json
{
    "course_name": "Matematik",
    "midterm_grade": 70,
    "final_grade": 80,
    "midterm_weight": 40,
    "final_weight": 60,
    "passing_grade": 60,
    "minimum_final_grade": 40
}
```

## Test Sonuçları

| Test | Sonuç |
|---|---|
| Öğrenci başarı tahmini | Başarılı |
| Ağırlıklı ortalama hesaplama | Başarılı |
| Harf notu hesaplama | Başarılı |
| Gerekli minimum final hesaplama | Başarılı |
| Minimum final şartı kontrolü | Başarılı |
| Devamsızlık kontrolü | Başarılı |
| PostgreSQL kayıt işlemleri | Başarılı |
| Postman POST testi | 201 Created |
| Postman GET testi | 200 OK |
| Hatalı veri kontrolü | 400 Bad Request |

## Docker

Uygulama ve PostgreSQL veritabanı ayrı Docker
konteynerlerinde çalışmaktadır.

- student-app: Flask uygulaması
- student-db: PostgreSQL veritabanı
- student-network: Konteynerler arasındaki iletişim ağı
- student-data: Kalıcı veritabanı depolama alanı

## Kurulum ve Çalıştırma

Projenin çalıştırılması için Docker Desktop gereklidir.

### 1. Projeyi indirme

```bash
git clone https://github.com/Aya2390/Student-Success-Prediction.git
cd Student-Success-Prediction
```

### 2. Docker ağını oluşturma

```bash
docker network create student-network
```

### 3. PostgreSQL konteynerini oluşturma

```bash
docker run -d --name student-db --network student-network -e POSTGRES_USER=student -e POSTGRES_PASSWORD=YOUR_PASSWORD -e POSTGRES_DB=studentdb -p 127.0.0.1:5433:5432 -v student-data:/var/lib/postgresql/data postgres:16
```

### 4. Veritabanı tablolarını oluşturma

PostgreSQL hazır olana kadar bekleyiniz.

```bash
docker exec student-db pg_isready -U student -d studentdb
```

PostgreSQL bağlantıları kabul etmeye başladıktan sonra:

```bash
docker cp schema.sql student-db:/schema.sql
docker exec student-db psql -U student -d studentdb -f /schema.sql
```

### 5. Docker imajını oluşturma

```bash
docker build -t student-success-app .
```

### 6. Veri setini aktarma

```bash
docker run --rm --network student-network -e DB_HOST=student-db -e DB_PORT=5432 -e DB_PASSWORD=YOUR_PASSWORD student-success-app python import_data.py
```

### 7. Uygulamayı çalıştırma

```bash
docker run -d --name student-app --network student-network -p 127.0.0.1:5000:5000 -e DB_HOST=student-db -e DB_PORT=5432 -e DB_PASSWORD=YOUR_PASSWORD student-success-app
```

### 8. Web sitesini açma

Ana sayfa:

http://127.0.0.1:5000

Ders başarı hesaplama:

http://127.0.0.1:5000/course-analysis

YOUR_PASSWORD yerine belirlediğiniz veritabanı
şifresini yazınız.

Kurulum adımları yeni bir kurulum içindir. Mevcut
konteynerler ve Docker ağı varsa yeniden oluşturulmaları
gerekmez.

## Modeli Yeniden Eğitme

Uygulama konteyneri çalışırken aşağıdaki komutlar
ile model yeniden eğitilebilir.

```bash
docker exec student-app python train_model.py
docker restart student-app
```

Eğitim sonucunda model performans değerleri terminalde
gösterilir ve test tahminleri PostgreSQL veritabanına
kaydedilir.

Yeniden eğitilen model mevcut uygulama konteynerinde
saklanır. Konteyner silinirse imajdaki model kullanılır.

## Sistemin Sınırlılıkları

- Başarı tahmini mevcut öğrenci veri setine dayanmaktadır.
- Tahmin sonuçları kesin başarı garantisi değildir.
- Ders hesaplamaları kullanıcının belirlediği kurallara dayanır.
- Harf notları üniversitelerin resmi değerlendirme
  sonuçları yerine geçmez.
- Uygulama yerel ortamda çalışmaktadır.
- Kullanıcı hesabı ve kişiye özel geçmiş sistemi bulunmamaktadır.
- Web arayüzündeki model performans değerleri sabittir.
  Farklı sonuçlarla yeniden eğitim yapılırsa güncellenmelidir.

## Gelecekte Yapılabilecek Geliştirmeler

- Daha büyük öğrenci veri setlerinin kullanılması
- Farklı makine öğrenmesi algoritmalarının karşılaştırılması
- Kullanıcı hesabı sisteminin eklenmesi
- Grafiksel başarı analizlerinin geliştirilmesi
- Uygulamanın internet üzerinden erişilebilir hale getirilmesi

## Veri Seti Kaynağı

UCI Machine Learning Repository - Student Performance

https://archive.ics.uci.edu/dataset/320/student+performance

## Proje Sahibi

Aya Ameer Salman Albadri

Veritabanı Yönetim Sistemleri

2026-2027 Güz Dönemi
