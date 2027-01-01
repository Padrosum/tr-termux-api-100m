# Türkçe Termux:API Ajan 100M (`tr-termux-api-100m`)

Padros Termux (`ajan` 56 Termux:API komutu + `ae` ve `termux-padros` ekosistem araçları, toplam **60 araç**, 9 grup) için sentetik Türkçe araç çağırma veri seti.

- **Lisans:** Apache License 2.0 (`LICENSE`) — hem sentetik veri dosyaları hem üretici betikler (`uret.py`, `arac_tanimlari.py`) Apache-2.0 altındadır.
- **İlgili model:** [Padrosum/padros-needle](https://github.com/Padrosum/padros-needle) · [Kaggle: alihankaraku/padros-needle-termux](https://www.kaggle.com/models/alihankaraku/padros-needle-termux)

## Kapsam ve sınırlılıklar

Bu derlem tamamen sentetik şablonlar ve rastgeleleştirilmiş parametrelerle üretilmiştir; kişisel mesaj, gerçek cihaz günlüğü veya üçüncü parti sohbet kaydı içermez. Yüksek hacimli şablon üretimi nedeniyle doğal Türkçe dağılımını tek başına temsil etmez; küçük modellerde ezber riskine karşı doğrulama ve çeldiricili kapsam-dışı ret örnekleriyle birlikte kullanılması önerilir.

## Bölüm özeti

| Bölüm | Diyalog | Token |
|---|---:|---:|
| Eğitim (`train-00..09.jsonl`) | 710.110 | **100.001.010** |
| Doğrulama (`validation.jsonl`) | 14.203 | **2.000.185** |
| Test (`test.jsonl`) | 14.244 | **2.000.081** |

- Şema: `id`, `domain`, `messages` + araç çağrısı + simüle `tool` JSON yanıtı + Türkçe özet (`Padrosum/tr-agent-100m` ile uyumlu biçim).
- Araç listesi ve OpenAI/Needle uyumlu şemalar: `araclar.json` ve `araclar_sema.json`.
- Token sayımları `sayim.json` içindeki `tokenizer_sha256` özetli Hugging Face `tokenizers` dosyasıyla yapılmıştır (tokenizer pakete dahil değildir).
- Bütünlük doğrulaması: `sha256sum -c SHA256SUMS`.

## Yeniden üretim

```bash
TOKENIZER_PATH=/yol/tokenizer.json python3 uret.py
sha256sum -c SHA256SUMS
```

## Destek ol

**Geliştiriciye destek ol:** [buymeacoffee.com/padrosum](https://buymeacoffee.com/padrosum)
