# 🎬 Video Subtitle Remover

Un'applicazione potente e facile da usare per rimuovere automaticamente i sottotitoli hardcoded dai video utilizzando tecniche di OCR e AI inpainting.

![Python](https://img.shields.io/badge/python-3.10+-blue.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)

## ✨ Caratteristiche

- 🎯 **Rilevamento automatico dei sottotitoli** usando OCR (EasyOCR)
- 🖼️ **Rimozione intelligente** con algoritmi di inpainting avanzati
- 🌍 **Supporto multilingua** (Italiano, Inglese, Spagnolo, Francese, Tedesco, Portoghese, e altri)
- 🎨 **Interfaccia web intuitiva** costruita con Streamlit
- ⚡ **Elaborazione batch** per video lunghi
- 🎚️ **Selezione regione personalizzata** per maggiore precisione
- 📊 **Anteprima in tempo reale** prima dell'elaborazione
- 🔊 **Conservazione audio** originale

## 🚀 Installazione

### Prerequisiti

1. **Python 3.10+**
2. **FFmpeg** (richiesto per l'elaborazione video)

#### Installazione FFmpeg

**Ubuntu/Debian:**
```bash
sudo apt-get update
sudo apt-get install ffmpeg
```

**macOS:**
```bash
brew install ffmpeg
```

**Windows:**
Scarica da [ffmpeg.org](https://ffmpeg.org/download.html) e aggiungi al PATH

### Installazione dell'applicazione

1. **Clona il repository:**
```bash
git clone <repository-url>
cd video_subtitle_remover
```

2. **Crea un ambiente virtuale:**
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# oppure
venv\Scripts\activate  # Windows
```

3. **Installa le dipendenze:**
```bash
pip install -r requirements.txt
```

4. **Verifica l'installazione:**
```bash
python -c "import cv2, easyocr, streamlit; print('Tutto OK!')"
```

## 📖 Utilizzo

### Interfaccia Web (Consigliato)

1. **Avvia l'applicazione:**
```bash
streamlit run app.py
```

2. **Apri il browser** all'indirizzo mostrato (di solito `http://localhost:8501`)

3. **Usa l'interfaccia:**
   - Carica il tuo video
   - Configura le impostazioni nella barra laterale
   - Visualizza l'anteprima del rilevamento
   - Clicca su "Rimuovi sottotitoli"
   - Scarica il video elaborato

### Uso programmatico (Python API)

```python
from pipeline import SubtitleRemovalPipeline

# Inizializza la pipeline
pipeline = SubtitleRemovalPipeline(
    video_path="input.mp4",
    output_path="output.mp4",
    languages=['it', 'en'],
    inpaint_method='telea'
)

# Ottieni info video
info = pipeline.get_video_info()
print(f"Durata: {info['duration_str']}, FPS: {info['fps']}")

# Genera anteprima
previews = pipeline.preview_inpainting(num_frames=3)

# Elabora il video
def progress_callback(progress, status):
    print(f"{progress*100:.1f}% - {status}")

output_path = pipeline.process_video(
    progress_callback=progress_callback,
    skip_frames=1  # Elabora tutti i frame
)

print(f"Video salvato in: {output_path}")
```

### Elaborazione con regione personalizzata

```python
# Elabora solo la parte inferiore del video
region = (0, 800, 1920, 280)  # x, y, width, height
output_path = pipeline.process_region_only(region=region)
```

## ⚙️ Configurazione

### Metodi di Inpainting

- **`telea`** (consigliato): Veloce, ottimo per regioni piccole
- **`ns`**: Più lento, migliore per regioni grandi
- **`hybrid`**: Combina entrambi i metodi

### Lingue Supportate

Codici lingua per OCR:
- `it` - Italiano
- `en` - Inglese
- `es` - Spagnolo
- `fr` - Francese
- `de` - Tedesco
- `pt` - Portoghese
- E molti altri...

### Ottimizzazione Prestazioni

**Per video lunghi:**
- Imposta `skip_frames=2` o `skip_frames=3` per elaborare meno frame
- Usa il metodo `telea` (più veloce)
- Abilita GPU se disponibile

**Per massima qualità:**
- Imposta `skip_frames=1` (elabora tutti i frame)
- Usa il metodo `hybrid`
- Seleziona tutte le lingue rilevanti

## 📁 Struttura del Progetto

```
video_subtitle_remover/
├── app.py                  # Interfaccia web Streamlit
├── pipeline.py             # Pipeline principale
├── config.py               # Configurazioni
├── requirements.txt        # Dipendenze Python
├── README.md              # Questa guida
├── modules/
│   ├── __init__.py
│   ├── video_processor.py  # Elaborazione video/frame
│   ├── subtitle_detector.py # Rilevamento OCR
│   └── inpainter.py        # Algoritmi di inpainting
├── uploads/               # Video caricati
├── outputs/              # Video elaborati
└── temp/                 # File temporanei
```

## 🔧 Moduli Principali

### VideoProcessor
Gestisce l'estrazione dei frame, la ricostruzione del video e l'audio.

```python
from modules import VideoProcessor

processor = VideoProcessor("video.mp4")
info = processor.get_video_info()
frames = processor.extract_sample_frames(count=5)
```

### SubtitleDetector
Rileva i sottotitoli usando OCR.

```python
from modules import SubtitleDetector

detector = SubtitleDetector(languages=['it', 'en'])
detections = detector.detect_text_regions(frame)
mask = detector.create_subtitle_mask(frame, detections)
```

### Inpainter
Rimuove i sottotitoli usando inpainting.

```python
from modules import Inpainter

inpainter = Inpainter(method='telea')
clean_frame = inpainter.inpaint_with_preprocessing(frame, mask)
```

## 🎯 Esempi d'Uso

### Esempio 1: Rimozione Base
```python
from pipeline import SubtitleRemovalPipeline

pipeline = SubtitleRemovalPipeline("video.mp4")
output = pipeline.process_video()
```

### Esempio 2: Con Configurazioni Personalizzate
```python
pipeline = SubtitleRemovalPipeline(
    video_path="video.mp4",
    languages=['it', 'en', 'es'],
    inpaint_method='hybrid',
    gpu=True
)
output = pipeline.process_video(skip_frames=2)
```

### Esempio 3: Anteprima e Verifica
```python
# Visualizza rilevamento
detection_previews = pipeline.preview_detection(num_frames=5)

# Visualizza rimozione
inpaint_previews = pipeline.preview_inpainting(num_frames=3)

# Se soddisfatto, elabora
output = pipeline.process_video()
```

## 🚧 Limitazioni

- **Dimensione file**: Massimo 500 MB (configurabile in `config.py`)
- **Qualità**: Funziona meglio con sottotitoli ben definiti e contrastati
- **Velocità**: L'elaborazione può richiedere tempo per video lunghi
- **Sottotitoli dinamici**: Funziona meglio con sottotitoli statici

## 🐛 Risoluzione Problemi

### Errore: "Cannot open video file"
- Verifica che il file video esista e sia leggibile
- Controlla che il formato sia supportato
- Assicurati che FFmpeg sia installato

### Errore: "EasyOCR initialization failed"
- Verifica la connessione internet (EasyOCR scarica modelli)
- Controlla lo spazio disco disponibile
- Prova con solo la lingua inglese: `languages=['en']`

### Prestazioni lente
- Riduci `skip_frames` (elabora meno frame)
- Usa il metodo `telea` invece di `hybrid`
- Abilita GPU se disponibile
- Riduci la risoluzione del video prima dell'elaborazione

### Sottotitoli non rilevati
- Aggiungi più lingue alla lista
- Verifica che i sottotitoli siano abbastanza contrastati
- Prova la selezione manuale della regione

## 🔬 Tecnologie Utilizzate

- **OpenCV**: Elaborazione immagini e video
- **EasyOCR**: Riconoscimento ottico caratteri
- **FFmpeg**: Manipolazione video e audio
- **Streamlit**: Interfaccia web
- **NumPy**: Calcoli numerici

## 📝 TODO / Funzionalità Future

- [ ] Supporto per LaMa inpainting (AI più avanzato)
- [ ] Elaborazione batch di più video
- [ ] Supporto per sottotitoli animati
- [ ] Interfaccia a riga di comando (CLI)
- [ ] Supporto per regioni multiple
- [ ] Cache dei risultati OCR
- [ ] Esportazione in più formati
- [ ] Anteprima real-time durante elaborazione

## 📄 Licenza

MIT License - Vedi LICENSE file per dettagli

## 🤝 Contributi

I contributi sono benvenuti! Per favore:

1. Fai un fork del repository
2. Crea un branch per la tua feature (`git checkout -b feature/AmazingFeature`)
3. Committa i tuoi cambiamenti (`git commit -m 'Add some AmazingFeature'`)
4. Pusha sul branch (`git push origin feature/AmazingFeature`)
5. Apri una Pull Request

## 📧 Supporto

Per problemi, domande o suggerimenti, apri una issue su GitHub.

## 🙏 Ringraziamenti

- EasyOCR per il motore OCR
- OpenCV per gli strumenti di elaborazione immagini
- Streamlit per il framework web
- FFmpeg per l'elaborazione video

---

**Nota**: Questa applicazione è destinata all'uso legittimo per la rimozione di sottotitoli da video di proprietà dell'utente. Rispetta sempre i diritti d'autore e le leggi locali.
