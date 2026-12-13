# AI destekli müşteri yorum analizi

Türkçe ve çok dilli müşteri yorumlarını DistilBERT ile analiz eden Streamlit uygulaması. Varsayılan olarak model doğrudan arayüzde çalışır; backend adresi veya API anahtarı gerekmez.

## Proje yapısı

```text
backend/
  app.py                 FastAPI uç noktaları ve API Key doğrulaması
  model/sentiment.py     DistilBERT duygu analizi
frontend/
  app.py                 Streamlit kullanıcı arayüzü
  client.py              Güvenli backend istemcisi
streamlit_app.py         Streamlit Cloud giriş dosyası
.env.example             Yerel yapılandırma örneği
```

## Gereksinimler

- Python 3.11 veya üzeri
- İlk analizde Hugging Face'ten model dosyalarını indirebilmek için internet erişimi

## Yerel kurulum

PowerShell'de proje kök dizininde:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements-dev.txt
```

Model, ilk analiz sırasında indirilir ve yerel önbellekte saklanır. `.env` dosyası varsayılan yerel kullanım için gerekmez.

## Çalıştırma

```powershell
streamlit run streamlit_app.py
```

Arayüz `http://localhost:8501` adresinde açılır. Model ilk kez yüklenirken bekleme olabilir; sonraki analizlerde bellekte önbelleğe alınır. Bu kullanım için API key oluşturmanız gerekmez.

## Streamlit Community Cloud

Streamlit Community Cloud'da giriş dosyası olarak `streamlit_app.py` seçin. Varsayılan yerel model kullanımı için **Secrets** veya ayrı backend servisi kurmanız gerekmez. Model, uygulamanın ilk analiz isteğinde indirilir.

## İsteğe bağlı FastAPI backend'i

Mevcut FastAPI servisini ayrıca kullanmak isterseniz, Streamlit ortamına hem `BACKEND_URL` hem de `API_KEY` değerlerini ekleyin. Uygulama ancak ikisi birlikte tanımlandığında API'ye istek gönderir; aksi takdirde yerel DistilBERT ile analiz eder. Backend'i ayrıca yayımlayın ve aynı `API_KEY` değerini backend ortamına verin. Gizli anahtarı depoya eklemeyin.

Yerelde backend'i çalıştırmak için, `.env.example` dosyasını isteğe bağlı olarak `.env` konumuna kopyalayıp `API_KEY` ve `BACKEND_URL` alanlarını ayarlayın; ardından:

```powershell
uvicorn backend.app:app --reload --host 127.0.0.1 --port 8000
```

Backend API anahtarı koruması altında çalışır. `GET /health` sağlık kontrolü, `POST /predict` duygu analizi uç noktasıdır.

## API örneği

UTF-8 destekli Python istemcisiyle:

```powershell
python -c "import os, requests; from dotenv import load_dotenv; load_dotenv(); r = requests.post('http://127.0.0.1:8000/predict', headers={'X-API-Key': os.environ['API_KEY']}, json={'text': 'Ürün hızlı ulaştı ve kalitesi çok iyi.'}, timeout=120); r.raise_for_status(); print(r.json())"
```

## Testler

```powershell
python -m pytest -q
```
