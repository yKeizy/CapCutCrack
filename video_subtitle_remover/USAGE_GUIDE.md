# 📘 Guida Completa all'Utilizzo

Questa guida fornisce istruzioni dettagliate per utilizzare Video Subtitle Remover in tutti i suoi modi.

## 📑 Indice

1. [Installazione](#installazione)
2. [Interfaccia Web](#interfaccia-web)
3. [Command Line Interface](#command-line-interface)
4. [Python API](#python-api)
5. [Configurazione Avanzata](#configurazione-avanzata)
6. [Risoluzione Problemi](#risoluzione-problemi)
7. [Best Practices](#best-practices)

---

## 🚀 Installazione

### Installazione Automatica (Consigliata)

```bash
# 1. Clona il repository
git clone <repository-url>
cd video_subtitle_remover

# 2. Esegui lo script di setup
chmod +x setup.sh
./setup.sh

# 3. Attiva l'ambiente virtuale
source venv/bin/activate
```

### Installazione Manuale

```bash
# 1. Crea ambiente virtuale
python3 -m venv venv
source venv/bin/activate  # Linux/Mac
# venv\Scripts\activate  # Windows

# 2. Installa dipendenze
pip install -r requirements.txt

# 3. Installa FFmpeg
# Ubuntu/Debian
sudo apt-get install ffmpeg

# macOS
brew install ffmpeg

# Windows: scarica da ffmpeg.org
```

---

## 🖥️ Interfaccia Web

### Avvio

```bash
streamlit run app.py
```

Apri il browser su `http://localhost:8501`

### Utilizzo

#### 1. Caricamento Video

- Clicca su "Carica il tuo video"
- Seleziona un file video (MP4, MOV, AVI, MKV, ecc.)
- Massimo 500 MB (configurabile)

#### 2. Configurazione

**Barra Laterale - Impostazioni:**

**Lingue OCR:**
- Seleziona le lingue dei sottotitoli
- Più lingue = rilevamento migliore ma più lento
- Consigliato: seleziona solo le lingue presenti

**Metodo di Rimozione:**
- `telea`: Veloce, ideale per piccole aree
- `ns`: Più accurato, meglio per grandi aree
- `hybrid`: Combina entrambi

**Opzioni di Elaborazione:**
- **GPU**: Accelera OCR (richiede CUDA)
- **Skip frames**: Elabora ogni N frame
  - `1` = tutti i frame (migliore qualità)
  - `2-3` = più veloce, qualità leggermente ridotta

**Regione Personalizzata:**
- Attiva per elaborare solo una zona specifica
- Utile quando i sottotitoli sono sempre nella stessa posizione

#### 3. Anteprima

Dopo il caricamento vedrai:
- **Info Video**: risoluzione, FPS, durata
- **Video Originale**: player integrato
- **Anteprima Rilevamento**: frame con sottotitoli evidenziati
- **Anteprima Rimozione**: confronto prima/dopo

#### 4. Elaborazione

- Clicca "▶️ Rimuovi sottotitoli"
- Attendi l'elaborazione (barra di progresso)
- Visualizza il risultato
- Scarica il video pulito

---

## 💻 Command Line Interface

### Comandi Base

```bash
# Uso semplice
python cli.py input.mp4 -o output.mp4

# Con lingue specifiche
python cli.py input.mp4 -o output.mp4 -l it en

# Metodo inpainting personalizzato
python cli.py input.mp4 -o output.mp4 -m hybrid

# Elabora ogni 2 frame (più veloce)
python cli.py input.mp4 -o output.mp4 -s 2

# Usa GPU
python cli.py input.mp4 -o output.mp4 --gpu
```

### Comandi Avanzati

```bash
# Info video
python cli.py input.mp4 --info

# Solo anteprima (non elabora)
python cli.py input.mp4 --preview-only

# Regione personalizzata (x, y, width, height)
python cli.py input.mp4 -o output.mp4 -r 0 800 1920 280

# Output dettagliato
python cli.py input.mp4 -o output.mp4 -v
```

### Esempi Pratici

**Video breve, massima qualità:**
```bash
python cli.py video.mp4 -o clean.mp4 -l it en -m hybrid -s 1
```

**Video lungo, elaborazione veloce:**
```bash
python cli.py long_video.mp4 -o clean.mp4 -m telea -s 3
```

**Sottotitoli in posizione fissa:**
```bash
python cli.py video.mp4 -o clean.mp4 -r 0 900 1920 180
```

### Help Completo

```bash
python cli.py --help
```

---

## 🐍 Python API

### Uso Base

```python
from pipeline import SubtitleRemovalPipeline

# Inizializza
pipeline = SubtitleRemovalPipeline("input.mp4")

# Elabora
output = pipeline.process_video()
print(f"Video salvato: {output}")
```

### Configurazione Personalizzata

```python
pipeline = SubtitleRemovalPipeline(
    video_path="input.mp4",
    output_path="output.mp4",
    languages=['it', 'en', 'es'],
    inpaint_method='hybrid',
    gpu=True
)

# Progress callback
def show_progress(progress, status):
    print(f"{progress*100:.0f}% - {status}")

output = pipeline.process_video(
    progress_callback=show_progress,
    skip_frames=2
)
```

### Anteprima e Verifica

```python
# Info video
info = pipeline.get_video_info()
print(f"Risoluzione: {info['width']}x{info['height']}")
print(f"FPS: {info['fps']}")
print(f"Durata: {info['duration_str']}")

# Anteprima rilevamento
detection_previews = pipeline.preview_detection(num_frames=5)
print(f"Generati {len(detection_previews)} frame")

# Anteprima inpainting
inpaint_previews = pipeline.preview_inpainting(num_frames=3)

# Accesso ai frame
for i, preview in enumerate(inpaint_previews):
    original = preview['original']
    mask = preview['mask']
    inpainted = preview['inpainted']
    comparison = preview['comparison']

    # Salva o elabora...
```

### Regione Personalizzata

```python
# Elabora solo bottom 20%
region = (0, 800, 1920, 280)  # x, y, width, height

output = pipeline.process_region_only(
    region=region,
    progress_callback=show_progress
)
```

### Uso Diretto dei Moduli

```python
from modules import VideoProcessor, SubtitleDetector, Inpainter
import cv2

# Estrai frame
processor = VideoProcessor("input.mp4")
sample_frames = processor.extract_sample_frames(count=10)

# Rileva sottotitoli
detector = SubtitleDetector(languages=['it', 'en'])

for frame in sample_frames:
    detections = detector.detect_text_regions(frame)
    print(f"Rilevati {len(detections)} testi")

    # Crea mask
    mask = detector.create_subtitle_mask(frame, detections)

    # Inpaint
    inpainter = Inpainter(method='telea')
    clean = inpainter.inpaint_with_preprocessing(frame, mask)

    # Salva...
```

### Batch Processing

```python
videos = ["video1.mp4", "video2.mp4", "video3.mp4"]

for video_path in videos:
    print(f"Elaborazione: {video_path}")

    pipeline = SubtitleRemovalPipeline(
        video_path=video_path,
        inpaint_method='telea',  # Veloce
        gpu=True
    )

    try:
        output = pipeline.process_video(skip_frames=2)
        print(f"✅ Completato: {output}")
    except Exception as e:
        print(f"❌ Errore: {e}")
    finally:
        pipeline.cleanup()
```

---

## ⚙️ Configurazione Avanzata

### File config.py

Modifica `config.py` per personalizzare:

```python
# Dimensione massima video
MAX_VIDEO_SIZE_MB = 1000  # Default: 500

# Formati supportati
SUPPORTED_FORMATS = ['.mp4', '.mov', '.avi', '.mkv']

# Lingue OCR
OCR_LANGUAGES = ['it', 'en', 'es']

# Soglia confidenza OCR
OCR_CONFIDENCE_THRESHOLD = 0.5  # 0.0 - 1.0

# Regione rilevamento sottotitoli
SUBTITLE_DETECTION_REGION = 0.2  # Bottom 20%

# Metodo inpainting
DEFAULT_INPAINTING_METHOD = 'telea'
INPAINT_RADIUS = 3  # Raggio di inpainting
```

### Ottimizzazione Prestazioni

**Per Video Lunghi:**
```python
pipeline = SubtitleRemovalPipeline(
    video_path="long_video.mp4",
    inpaint_method='telea',  # Più veloce
    gpu=True
)

output = pipeline.process_video(
    skip_frames=3  # Elabora 1 frame ogni 3
)
```

**Per Massima Qualità:**
```python
pipeline = SubtitleRemovalPipeline(
    video_path="video.mp4",
    inpaint_method='hybrid',  # Migliore qualità
    gpu=True
)

output = pipeline.process_video(
    skip_frames=1  # Tutti i frame
)
```

**Bilanciamento Velocità/Qualità:**
```python
pipeline = SubtitleRemovalPipeline(
    video_path="video.mp4",
    inpaint_method='ns',
    gpu=True
)

output = pipeline.process_video(
    skip_frames=2  # Compromesso
)
```

### GPU Acceleration

**Abilitare GPU per OCR:**
```python
pipeline = SubtitleRemovalPipeline(
    video_path="video.mp4",
    gpu=True  # Richiede CUDA
)
```

**Verifica supporto GPU:**
```python
import torch
print(f"CUDA disponibile: {torch.cuda.is_available()}")
print(f"GPU: {torch.cuda.get_device_name(0)}")
```

---

## 🔧 Risoluzione Problemi

### Errori Comuni

#### "Cannot open video file"
**Cause:**
- File non esiste o percorso errato
- Formato non supportato
- FFmpeg non installato

**Soluzione:**
```bash
# Verifica file
ls -lh input.mp4

# Verifica FFmpeg
ffmpeg -version

# Converti formato
ffmpeg -i input.avi -c:v libx264 -c:a aac output.mp4
```

#### "EasyOCR initialization failed"
**Cause:**
- Manca connessione internet
- Spazio disco insufficiente
- Lingue non supportate

**Soluzione:**
```python
# Prova con solo inglese
pipeline = SubtitleRemovalPipeline(
    video_path="input.mp4",
    languages=['en']  # Più semplice
)

# Manualmente scarica modelli
import easyocr
reader = easyocr.Reader(['en'])
```

#### Prestazioni Lente
**Soluzioni:**
1. Riduci skip_frames
2. Usa metodo 'telea'
3. Abilita GPU
4. Riduci risoluzione video

```bash
# Riduci risoluzione con ffmpeg
ffmpeg -i input.mp4 -vf scale=1280:720 input_720p.mp4
```

#### Sottotitoli Non Rilevati
**Soluzioni:**
1. Aggiungi più lingue
2. Riduci confidence_threshold in config.py
3. Usa regione personalizzata
4. Verifica contrasto sottotitoli

```python
# Regione manuale
region = (0, 800, 1920, 280)
output = pipeline.process_region_only(region)
```

---

## 📚 Best Practices

### Preparazione Video

1. **Verifica Qualità**
   - Risoluzione minima: 720p
   - Sottotitoli ben leggibili
   - Buon contrasto testo/sfondo

2. **Formato Consigliato**
   - MP4 (H.264 + AAC)
   - FPS costante (30 o 60)

### Selezione Parametri

**Per Sottotitoli Piccoli:**
```python
# Metodo veloce, buoni risultati
pipeline = SubtitleRemovalPipeline(
    inpaint_method='telea',
    languages=['it', 'en']
)
output = pipeline.process_video(skip_frames=1)
```

**Per Sottotitoli Grandi:**
```python
# Metodo più accurato
pipeline = SubtitleRemovalPipeline(
    inpaint_method='hybrid',
    languages=['it', 'en']
)
output = pipeline.process_video(skip_frames=1)
```

**Per Video Multilingua:**
```python
# Tutte le lingue necessarie
pipeline = SubtitleRemovalPipeline(
    languages=['it', 'en', 'es', 'fr', 'de']
)
```

### Workflow Consigliato

1. **Prova con Anteprima**
```python
pipeline = SubtitleRemovalPipeline("video.mp4")
previews = pipeline.preview_inpainting(num_frames=5)
# Verifica risultati
```

2. **Ottimizza Parametri**
```python
# Se l'anteprima è buona, elabora
output = pipeline.process_video()

# Se no, cambia metodo
pipeline.inpaint_method = 'hybrid'
output = pipeline.process_video()
```

3. **Salva Configurazione**
```python
# Per video simili, usa stessi parametri
config = {
    'languages': ['it', 'en'],
    'method': 'telea',
    'skip_frames': 2
}

for video in video_list:
    pipeline = SubtitleRemovalPipeline(video, **config)
    pipeline.process_video()
```

### Gestione Memoria

**Per Video Grandi:**
```python
# Elabora e pulisci
pipeline = SubtitleRemovalPipeline("large_video.mp4")
output = pipeline.process_video(skip_frames=3)
pipeline.cleanup()  # Libera memoria

# O usa context manager (TODO: da implementare)
```

### Controllo Qualità

```python
# Dopo elaborazione, confronta
import cv2

# Apri entrambi i video
original = cv2.VideoCapture("input.mp4")
processed = cv2.VideoCapture("output.mp4")

# Confronta frame random
# ...
```

---

## 📞 Supporto

Per ulteriore assistenza:

- **Documentazione**: Leggi `README.md`
- **Esempi**: Vedi `examples.py`
- **Issues**: Apri una issue su GitHub
- **Email**: [tua-email]

---

**Nota**: Questa guida è in continuo aggiornamento. Controlla regolarmente per nuove funzionalità e best practices.
