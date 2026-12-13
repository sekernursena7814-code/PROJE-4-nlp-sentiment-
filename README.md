---
title: AI destekli müşteri yorum API'si
emoji: 🤖
colorFrom: purple
colorTo: pink
sdk: docker
app_port: 7860
---

# AI destekli müşteri yorum analizi

Türkçe ve çok dilli müşteri yorumlarını fine-tuned, DistilBERT tabanlı bir modelle analiz eden FastAPI + Streamlit prototipi.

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
- İlk model tahmininde Hugging Face model dosyalarını indirebilmek için internet erişimi

## Yerel kurulum

PowerShell'de proje kök dizininde:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements-dev.txt
Copy-Item .env.example .env
```

`.env` içindeki `API_KEY` değerini güçlü, rastgele bir anahtarla değiştirin. Örnek üretim komutu:

```powershell
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

`.env` ve model dosyaları Git'e eklenmemelidir. Model ilk tahminde Hugging Face Hub'dan indirilir ve yerel önbellekte tutulur.

## Çalıştırma

İki PowerShell penceresi açın ve her ikisinde de sanal ortamı etkinleştirin.

Backend:

```powershell
uvicorn backend.app:app --reload --host 127.0.0.1 --port 8000
```

Streamlit arayüzü:

```powershell
streamlit run streamlit_app.py
```

Arayüz `http://localhost:8501` adresinde, API dokümantasyonu `http://127.0.0.1:8000/docs` adresinde açılır. Backend, `X-API-Key` başlığında `.env` içindeki `API_KEY` değerini ister. Sağlık kontrolü `GET /health`, duygu analizi `POST /predict` uç noktalarındadır.

## Streamlit Community Cloud

1. Kodu GitHub deposuna gönderin.
2. Streamlit Community Cloud'da giriş dosyası olarak `streamlit_app.py` seçin (`frontend/app.py` doğrudan giriş dosyası olarak da desteklenir).
3. Uygulama ayarlarının **Secrets** bölümüne aşağıdakileri ekleyin:

   ```toml
   BACKEND_URL = "https://<yayindaki-backend-adresi>"
   API_KEY = "<backend-ile-ayni-guclu-anahtar>"
   ```

4. Aşağıdaki adımlarla FastAPI backend'ini Hugging Face Spaces'te yayımlayın ve Secrets'ta aynı `API_KEY` değerini tanımlayın.

Streamlit Community Cloud yalnızca arayüzü çalıştırır; FastAPI servisini kendiliğinden yayınlamaz. Bu nedenle bulut arayüzünün çalışması için backend'in ayrıca yayınlanmış olması gerekir. Yerel denemede `.env` içindeki varsayılan `BACKEND_URL` kullanılabilir.

### FastAPI backend'ini Hugging Face Spaces'te yayınlama

1. Hugging Face'te **New Space** oluşturun ve SDK olarak **Docker** seçin. Bu depoda gerekli `Dockerfile` ve Space ayarları hazırdır.
2. Space'e kod göndermek için GitHub deposunda **Settings → Secrets and variables → Actions** bölümünde:
   - `HF_SPACE_ID` adlı bir **repository variable** oluşturup değerini `Hugging Face kullanıcı adı/Space adı` biçiminde ayarlayın (ör. `kullanici/nlp-sentiment-api`).
   - `HF_TOKEN` adlı bir **repository secret** oluşturup Hugging Face yazma yetkili token'ınızı ekleyin. Token'ı kaynak koda veya sohbete koymayın.
3. Hugging Face Space **Settings → Variables and secrets** bölümünde `API_KEY` adlı bir **secret** ekleyin. Güçlü anahtarı şu komutla üretebilirsiniz:

   ```powershell
   python -c "import secrets; print(secrets.token_urlsafe(32))"
   ```

4. GitHub'daki `main` dalına gönderilen kod, GitHub Actions ile Space'e eşitlenir. Space hazır olduğunda backend adresiniz `https://<kullanici-adi>-<space-adi>.hf.space` biçimindedir.
5. Streamlit Community Cloud **App settings → Secrets** bölümüne bu adresi `BACKEND_URL`, aynı güçlü anahtarı da `API_KEY` olarak girin. `BACKEND_URL` sonuna `/predict` eklemeyin.

HF Space ilk açılışta modeli indirir; ücretsiz CPU Space'ler boşta kalınca uykuya geçebilir ve ilk istek gecikebilir. Model dosyalarını Git'e eklemeyin.

## API örneği

UTF-8 destekli Python istemcisiyle:

```powershell
python -c "import os, requests; from dotenv import load_dotenv; load_dotenv(); r = requests.post('http://127.0.0.1:8000/predict', headers={'X-API-Key': os.environ['API_KEY']}, json={'text': 'Ürün hızlı ulaştı ve kalitesi çok iyi.'}, timeout=120); r.raise_for_status(); print(r.json())"
```

## Testler

```powershell
python -m pytest -q
```
