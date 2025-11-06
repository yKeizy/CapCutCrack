# 🎬 Video Subtitle Remover

## Nuovo Progetto nel Repository

Questo repository ora contiene **Video Subtitle Remover**, un'applicazione completamente nuova e legittima per rimuovere i sottotitoli hardcoded dai video.

---

## 📂 Struttura del Repository

```
CapCutCrack/
├── CapCutCrack/              # Progetto originale CapCut
├── video_subtitle_remover/   # 🆕 NUOVO: Video Subtitle Remover
│   ├── app.py               # Interfaccia web Streamlit
│   ├── cli.py               # Command Line Interface
│   ├── pipeline.py          # Pipeline principale
│   ├── config.py            # Configurazioni
│   ├── requirements.txt     # Dipendenze
│   ├── setup.sh            # Script di installazione
│   ├── examples.py         # Esempi di utilizzo
│   ├── README.md           # Documentazione completa
│   ├── USAGE_GUIDE.md      # Guida all'uso dettagliata
│   └── modules/            # Moduli core
│       ├── video_processor.py
│       ├── subtitle_detector.py
│       └── inpainter.py
└── README.md               # Questo file
```

---

## 🚀 Quick Start

### 1. Naviga alla Cartella del Progetto

```bash
cd video_subtitle_remover
```

### 2. Installazione Rapida

```bash
# Esegui lo script di setup
./setup.sh

# Attiva l'ambiente virtuale
source venv/bin/activate
```

### 3. Avvia l'Applicazione

**Interfaccia Web:**
```bash
streamlit run app.py
```

**Command Line:**
```bash
python cli.py input.mp4 -o output.mp4
```

**Python API:**
```python
from pipeline import SubtitleRemovalPipeline

pipeline = SubtitleRemovalPipeline("input.mp4")
output = pipeline.process_video()
```

---

## ✨ Caratteristiche Principali

- 🎯 **Rilevamento Automatico** dei sottotitoli con OCR
- 🖼️ **Rimozione Intelligente** usando inpainting AI
- 🌍 **Supporto Multilingua** (Italiano, Inglese, Spagnolo, ecc.)
- 🎨 **Interfaccia Web Intuitiva** con Streamlit
- ⚡ **Elaborazione Veloce** con opzioni di ottimizzazione
- 🎚️ **Regioni Personalizzate** per maggiore precisione
- 📊 **Anteprima Real-time** prima dell'elaborazione

---

## 📖 Documentazione Completa

Tutta la documentazione si trova nella cartella `video_subtitle_remover/`:

- **[README.md](video_subtitle_remover/README.md)** - Documentazione completa del progetto
- **[USAGE_GUIDE.md](video_subtitle_remover/USAGE_GUIDE.md)** - Guida dettagliata all'uso
- **[examples.py](video_subtitle_remover/examples.py)** - Esempi di codice

---

## 🔧 Requisiti

- **Python 3.10+**
- **FFmpeg** (per elaborazione video)
- **Dipendenze Python** (installate automaticamente con setup.sh):
  - opencv-python
  - easyocr
  - streamlit
  - numpy
  - e altre...

---

## 💡 Esempi di Utilizzo

### Interfaccia Web

L'interfaccia web è il modo più semplice per utilizzare l'applicazione:

1. Avvia: `streamlit run app.py`
2. Carica il tuo video
3. Configura le impostazioni
4. Visualizza l'anteprima
5. Elabora e scarica

### Command Line

```bash
# Uso base
python cli.py video.mp4 -o clean.mp4

# Con configurazioni personalizzate
python cli.py video.mp4 -o clean.mp4 -l it en -m hybrid --gpu

# Elaborazione veloce (salta frame)
python cli.py video.mp4 -o clean.mp4 -s 3

# Solo regione specifica
python cli.py video.mp4 -o clean.mp4 -r 0 800 1920 280

# Info video
python cli.py video.mp4 --info
```

### Python API

```python
from pipeline import SubtitleRemovalPipeline

# Inizializza con configurazioni
pipeline = SubtitleRemovalPipeline(
    video_path="video.mp4",
    languages=['it', 'en'],
    inpaint_method='telea',
    gpu=True
)

# Anteprima
previews = pipeline.preview_inpainting(num_frames=5)

# Elabora con callback
def progress(pct, status):
    print(f"{pct*100:.0f}% - {status}")

output = pipeline.process_video(
    progress_callback=progress,
    skip_frames=1
)

print(f"Video salvato: {output}")
```

---

## 🛠️ Tecnologie Utilizzate

- **OpenCV** - Elaborazione immagini e video
- **EasyOCR** - Riconoscimento ottico caratteri multilingua
- **FFmpeg** - Manipolazione video e audio
- **Streamlit** - Interfaccia web interattiva
- **NumPy** - Calcoli numerici
- **Python 3.10+** - Linguaggio di programmazione

---

## 📊 Come Funziona

1. **Estrazione Frame**: Il video viene diviso in frame individuali
2. **Rilevamento OCR**: EasyOCR identifica i testi nei frame
3. **Creazione Mask**: Viene creata una maschera per le aree con sottotitoli
4. **Inpainting AI**: Gli algoritmi ricostruiscono lo sfondo
5. **Ricostruzione**: I frame puliti vengono riassemblati con l'audio originale

---

## 🎯 Casi d'Uso

- Rimuovere sottotitoli hardcoded da video personali
- Preparare video per nuovi sottotitoli
- Pulire video per presentazioni professionali
- Rimuovere watermark testuali
- Elaborazione batch di contenuti video

---

## ⚡ Prestazioni

| Video | Risoluzione | Durata | Tempo di Elaborazione* |
|-------|-------------|---------|------------------------|
| Corto | 1080p | 1 min | ~2-3 min |
| Medio | 1080p | 5 min | ~8-12 min |
| Lungo | 1080p | 30 min | ~40-60 min |

*Con skip_frames=2, metodo telea, senza GPU

**Ottimizzazioni:**
- Usa GPU: -50% tempo
- skip_frames=3: -60% tempo
- Metodo telea: -30% tempo vs hybrid

---

## 🐛 Limitazioni Note

- Funziona meglio con sottotitoli statici e ben contrastati
- L'elaborazione può richiedere tempo per video lunghi
- Richiede FFmpeg installato nel sistema
- Dimensione file limitata (configurabile, default 500MB)

---

## 🤝 Contributi

I contributi sono benvenuti!

1. Fork il repository
2. Crea un branch (`git checkout -b feature/AmazingFeature`)
3. Commit le modifiche (`git commit -m 'Add AmazingFeature'`)
4. Push al branch (`git push origin feature/AmazingFeature`)
5. Apri una Pull Request

---

## 📄 Licenza

Video Subtitle Remover è rilasciato sotto licenza MIT.

---

## 📞 Supporto

- **Documentazione**: Vedi [README.md](video_subtitle_remover/README.md)
- **Guida**: Vedi [USAGE_GUIDE.md](video_subtitle_remover/USAGE_GUIDE.md)
- **Esempi**: Esegui `python examples.py`
- **Issues**: Apri una issue su GitHub

---

## 🌟 Prossime Funzionalità

- [ ] Supporto LaMa inpainting (AI più avanzato)
- [ ] Interfaccia drag & drop migliorata
- [ ] Elaborazione in background
- [ ] Supporto per sottotitoli animati
- [ ] Export in più formati
- [ ] API REST per integrazione
- [ ] App mobile

---

## 🙏 Ringraziamenti

- **EasyOCR** - Per il fantastico motore OCR
- **OpenCV** - Per gli strumenti di elaborazione immagini
- **Streamlit** - Per il framework web semplice e potente
- **FFmpeg** - Per le capacità di elaborazione video

---

**⚠️ Nota Importante**: Questa applicazione è destinata all'uso legittimo per la rimozione di sottotitoli da video di proprietà dell'utente. Rispetta sempre i diritti d'autore e le leggi locali.

---

## 🚀 Inizia Subito

```bash
cd video_subtitle_remover
./setup.sh
source venv/bin/activate
streamlit run app.py
```

**Buona rimozione dei sottotitoli! 🎬✨**
