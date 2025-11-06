"""
Esempi di utilizzo della Video Subtitle Remover API
"""

import os
from pipeline import SubtitleRemovalPipeline
from modules import VideoProcessor, SubtitleDetector, Inpainter
import cv2


def example_basic_usage():
    """
    Esempio 1: Uso base
    Rimuovi sottotitoli da un video con configurazioni predefinite
    """
    print("=" * 60)
    print("Esempio 1: Uso Base")
    print("=" * 60)

    video_path = "input.mp4"

    # Verifica che il file esista
    if not os.path.exists(video_path):
        print(f"⚠️  File non trovato: {video_path}")
        print("Crea un file video di test o modifica il percorso")
        return

    # Inizializza la pipeline
    pipeline = SubtitleRemovalPipeline(video_path)

    # Ottieni informazioni sul video
    info = pipeline.get_video_info()
    print(f"\n📹 Info Video:")
    print(f"   Risoluzione: {info['width']}x{info['height']}")
    print(f"   FPS: {info['fps']:.2f}")
    print(f"   Durata: {info['duration_str']}")

    # Elabora
    print("\n🚀 Elaborazione in corso...")
    output_path = pipeline.process_video()

    print(f"✅ Completato! Output: {output_path}")


def example_custom_settings():
    """
    Esempio 2: Configurazioni personalizzate
    Usa impostazioni specifiche per lingue, metodi, ecc.
    """
    print("\n" + "=" * 60)
    print("Esempio 2: Configurazioni Personalizzate")
    print("=" * 60)

    video_path = "input.mp4"

    if not os.path.exists(video_path):
        print(f"⚠️  File non trovato: {video_path}")
        return

    # Pipeline con configurazioni avanzate
    pipeline = SubtitleRemovalPipeline(
        video_path=video_path,
        output_path="output_custom.mp4",
        languages=['it', 'en', 'es'],  # Lingue multiple
        inpaint_method='hybrid',       # Metodo ibrido
        gpu=True                       # Usa GPU se disponibile
    )

    # Progress callback
    def show_progress(progress, status):
        bar_length = 40
        filled = int(bar_length * progress)
        bar = '█' * filled + '░' * (bar_length - filled)
        print(f"\r{bar} {progress*100:.1f}% - {status}", end='', flush=True)

    print("\n🚀 Elaborazione...")
    output_path = pipeline.process_video(
        progress_callback=show_progress,
        skip_frames=2  # Elabora ogni 2 frame per velocità
    )

    print(f"\n✅ Output: {output_path}")


def example_preview_before_processing():
    """
    Esempio 3: Anteprima prima dell'elaborazione
    Visualizza il rilevamento dei sottotitoli prima di processare
    """
    print("\n" + "=" * 60)
    print("Esempio 3: Anteprima Rilevamento")
    print("=" * 60)

    video_path = "input.mp4"

    if not os.path.exists(video_path):
        print(f"⚠️  File non trovato: {video_path}")
        return

    pipeline = SubtitleRemovalPipeline(video_path)

    # Genera anteprime di rilevamento
    print("\n🔍 Generazione anteprime rilevamento...")
    detection_previews = pipeline.preview_detection(num_frames=5)
    print(f"✅ Generati {len(detection_previews)} frame")

    # Salva anteprime
    os.makedirs("previews", exist_ok=True)
    for i, frame in enumerate(detection_previews):
        preview_path = f"previews/detection_{i + 1}.jpg"
        cv2.imwrite(preview_path, frame)
        print(f"   Salvato: {preview_path}")

    # Genera anteprime inpainting
    print("\n✨ Generazione anteprime rimozione...")
    inpaint_previews = pipeline.preview_inpainting(num_frames=3)
    print(f"✅ Generati {len(inpaint_previews)} confronti")

    # Salva confronti
    for i, preview in enumerate(inpaint_previews):
        comparison_path = f"previews/comparison_{i + 1}.jpg"
        cv2.imwrite(comparison_path, preview['comparison'])
        print(f"   Salvato: {comparison_path}")

    print("\n📁 Visualizza le anteprime nella cartella 'previews/'")


def example_custom_region():
    """
    Esempio 4: Elaborazione di una regione specifica
    Rimuovi sottotitoli solo da una parte del video
    """
    print("\n" + "=" * 60)
    print("Esempio 4: Regione Personalizzata")
    print("=" * 60)

    video_path = "input.mp4"

    if not os.path.exists(video_path):
        print(f"⚠️  File non trovato: {video_path}")
        return

    pipeline = SubtitleRemovalPipeline(video_path)

    # Ottieni dimensioni video
    info = pipeline.get_video_info()
    width = info['width']
    height = info['height']

    # Definisci regione (bottom 20% del video)
    region_height = int(height * 0.2)
    region = (0, height - region_height, width, region_height)

    print(f"\n📐 Regione selezionata:")
    print(f"   X: {region[0]}, Y: {region[1]}")
    print(f"   Larghezza: {region[2]}, Altezza: {region[3]}")

    print("\n🚀 Elaborazione regione...")
    output_path = pipeline.process_region_only(region=region)

    print(f"✅ Output: {output_path}")


def example_module_usage():
    """
    Esempio 5: Uso diretto dei moduli
    Usa i singoli moduli per controllo avanzato
    """
    print("\n" + "=" * 60)
    print("Esempio 5: Uso Diretto dei Moduli")
    print("=" * 60)

    video_path = "input.mp4"

    if not os.path.exists(video_path):
        print(f"⚠️  File non trovato: {video_path}")
        return

    # 1. Usa VideoProcessor
    print("\n📹 Estrazione frame...")
    processor = VideoProcessor(video_path)

    # Estrai alcuni frame campione
    sample_frames = processor.extract_sample_frames(count=3)
    print(f"✅ Estratti {len(sample_frames)} frame")

    # 2. Usa SubtitleDetector
    print("\n🔍 Rilevamento sottotitoli...")
    detector = SubtitleDetector(languages=['it', 'en'])

    for i, frame in enumerate(sample_frames):
        detections = detector.detect_text_regions(frame)
        print(f"   Frame {i + 1}: {len(detections)} testi rilevati")

        for det in detections:
            print(f"      - '{det['text'][:30]}...' (confidence: {det['confidence']:.2f})")

    # 3. Usa Inpainter
    print("\n✨ Inpainting...")
    inpainter = Inpainter(method='telea')

    for i, frame in enumerate(sample_frames):
        # Rileva sottotitoli
        detections = detector.detect_text_regions(frame)

        # Crea mask
        mask = detector.create_subtitle_mask(frame, detections)

        # Inpaint
        if cv2.countNonZero(mask) > 0:
            clean_frame = inpainter.inpaint_with_preprocessing(frame, mask)
            print(f"   Frame {i + 1}: inpainting completato")

            # Salva
            os.makedirs("output_frames", exist_ok=True)
            cv2.imwrite(f"output_frames/clean_frame_{i + 1}.jpg", clean_frame)
        else:
            print(f"   Frame {i + 1}: nessun sottotitolo rilevato")

    print("✅ Frame processati salvati in 'output_frames/'")


def example_batch_processing():
    """
    Esempio 6: Elaborazione batch di più video
    """
    print("\n" + "=" * 60)
    print("Esempio 6: Elaborazione Batch")
    print("=" * 60)

    video_files = [
        "video1.mp4",
        "video2.mp4",
        "video3.mp4"
    ]

    # Verifica file esistenti
    existing_files = [f for f in video_files if os.path.exists(f)]

    if not existing_files:
        print("⚠️  Nessun file video trovato")
        print(f"Crea alcuni file: {', '.join(video_files)}")
        return

    print(f"\n📁 Trovati {len(existing_files)} video da elaborare\n")

    results = []

    for i, video_path in enumerate(existing_files, 1):
        print(f"[{i}/{len(existing_files)}] Elaborazione: {video_path}")

        try:
            pipeline = SubtitleRemovalPipeline(
                video_path=video_path,
                inpaint_method='telea',  # Metodo veloce per batch
                gpu=True
            )

            output_path = pipeline.process_video(skip_frames=2)

            results.append({
                'input': video_path,
                'output': output_path,
                'status': 'success'
            })

            print(f"   ✅ Completato: {output_path}\n")

        except Exception as e:
            print(f"   ❌ Errore: {e}\n")
            results.append({
                'input': video_path,
                'output': None,
                'status': 'failed',
                'error': str(e)
            })

    # Riepilogo
    print("\n" + "=" * 60)
    print("Riepilogo Elaborazione Batch")
    print("=" * 60)

    success_count = sum(1 for r in results if r['status'] == 'success')
    failed_count = len(results) - success_count

    print(f"\n✅ Successi: {success_count}")
    print(f"❌ Falliti: {failed_count}")

    if failed_count > 0:
        print("\nVideo falliti:")
        for r in results:
            if r['status'] == 'failed':
                print(f"   - {r['input']}: {r['error']}")


def main():
    """Esegui tutti gli esempi"""
    print("\n🎬 Video Subtitle Remover - Esempi di Utilizzo\n")

    examples = [
        ("Uso Base", example_basic_usage),
        ("Configurazioni Personalizzate", example_custom_settings),
        ("Anteprima Rilevamento", example_preview_before_processing),
        ("Regione Personalizzata", example_custom_region),
        ("Uso Diretto Moduli", example_module_usage),
        ("Elaborazione Batch", example_batch_processing),
    ]

    print("Esempi disponibili:")
    for i, (name, _) in enumerate(examples, 1):
        print(f"   {i}. {name}")

    print("\n📝 Nota: Assicurati di avere file video di test prima di eseguire")
    print("         Modifica i percorsi dei file negli esempi se necessario\n")

    # Decommentare per eseguire un esempio specifico:
    # example_basic_usage()
    # example_custom_settings()
    # example_preview_before_processing()
    # example_custom_region()
    # example_module_usage()
    # example_batch_processing()


if __name__ == "__main__":
    main()
