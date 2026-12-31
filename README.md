# Türkçe Termux:API Ajan 100M (`tr-termux-api-100m`)

Padros Termux (`ajan` 56 Termux:API komutu + 4/6 `ae` ve `termux-padros` ekosistem aracı, toplam **60 araç**, 9 grup) için sentetik Türkçe araç çağırma veri seti.

## Bölüm özeti

| Bölüm | Diyalog | Token (`Asya-Karar` tokenizer) |
|---|---:|---:|
| Eğitim (`train-00..09.jsonl`) | 710.110 | **100.001.010** |
| Doğrulama (`validation.jsonl`) | ~14.200 | **2.000.185** |
| Test (`test.jsonl`) | ~14.200 | **2.000.081** |

- Şema: `Padrosum/tr-agent-100m` ile uyumlu (`id`, `domain`, `messages` + `{"arac": ...}` + simüle `tool` JSON yanıtı + Türkçe özet).
- Araç listesi ve OpenAI/Needle uyumlu şemalar: `araclar.json` ve `araclar_sema.json`.
- Bütünlük doğrulaması: `sha256sum -c SHA256SUMS`.

## Yeniden üretim

```bash
python3 uret.py
sha256sum -c SHA256SUMS
```

## Destek ol

**Geliştiriciye destek ol:** [buymeacoffee.com/padrosum](https://buymeacoffee.com/padrosum)
