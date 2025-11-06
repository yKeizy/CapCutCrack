"""
Demo Test Script - Prova i moduli senza video completo
"""

import cv2
import numpy as np
import sys
import os

# Aggiungi il path dei moduli
sys.path.insert(0, '/home/user/CapCutCrack/video_subtitle_remover')

from modules import SubtitleDetector, Inpainter

print("🎬 Video Subtitle Remover - Demo Test\n")
print("=" * 60)

# Crea un frame di test con sottotitoli simulati
print("\n1️⃣ Creazione frame di test con sottotitoli...")

# Crea un frame 1920x1080 con sfondo blu
frame = np.zeros((1080, 1920, 3), dtype=np.uint8)
frame[:] = (100, 50, 50)  # Sfondo blu scuro

# Aggiungi un rettangolo colorato (simula contenuto video)
cv2.rectangle(frame, (400, 300), (1500, 700), (180, 120, 60), -1)
cv2.circle(frame, (960, 500), 150, (60, 180, 120), -1)

# Aggiungi sottotitoli simulati nella parte inferiore
subtitle_text = "Questo è un sottotitolo di test"
font = cv2.FONT_HERSHEY_SIMPLEX
font_scale = 2
thickness = 3
color = (255, 255, 255)  # Bianco

# Calcola posizione centrale per il testo
text_size = cv2.getTextSize(subtitle_text, font, font_scale, thickness)[0]
text_x = (1920 - text_size[0]) // 2
text_y = 950

# Aggiungi sfondo nero per i sottotitoli
cv2.rectangle(frame, (text_x - 20, text_y - text_size[1] - 20),
              (text_x + text_size[0] + 20, text_y + 20), (0, 0, 0), -1)

# Aggiungi il testo
cv2.putText(frame, subtitle_text, (text_x, text_y),
            font, font_scale, color, thickness)

# Salva frame originale
os.makedirs('/tmp/demo_test', exist_ok=True)
cv2.imwrite('/tmp/demo_test/frame_original.jpg', frame)
print("   ✅ Frame creato e salvato")

# Test rilevamento sottotitoli
print("\n2️⃣ Test rilevamento sottotitoli con OCR...")
print("   Inizializzazione EasyOCR (può richiedere qualche secondo)...")

try:
    detector = SubtitleDetector(languages=['en', 'it'], gpu=False)
    print("   ✅ Detector inizializzato")

    print("   Rilevamento testo nel frame...")
    detections = detector.detect_text_regions(frame, bottom_region_only=True)

    print(f"\n   📊 Risultati rilevamento:")
    print(f"      Testi rilevati: {len(detections)}")

    for i, det in enumerate(detections, 1):
        print(f"      {i}. Testo: '{det['text']}'")
        print(f"         Confidence: {det['confidence']:.2%}")
        print(f"         Posizione: {det['bbox']}")

    # Visualizza rilevamento
    frame_detected = detector.visualize_detections(frame, detections)
    cv2.imwrite('/tmp/demo_test/frame_detected.jpg', frame_detected)
    print("\n   ✅ Rilevamento visualizzato e salvato")

    # Crea mask
    print("\n3️⃣ Creazione mask per inpainting...")
    mask = detector.create_subtitle_mask(frame, detections, padding=15)
    cv2.imwrite('/tmp/demo_test/mask.jpg', mask)

    # Statistiche mask
    mask_pixels = np.sum(mask > 0)
    total_pixels = mask.shape[0] * mask.shape[1]
    mask_percentage = (mask_pixels / total_pixels) * 100

    print(f"   ✅ Mask creata")
    print(f"      Pixel da rimuovere: {mask_pixels:,}")
    print(f"      Percentuale frame: {mask_percentage:.2f}%")

    # Test inpainting
    print("\n4️⃣ Test inpainting (rimozione sottotitoli)...")

    # Prova tutti e 3 i metodi
    methods = ['telea', 'ns', 'hybrid']

    for method in methods:
        print(f"\n   Metodo: {method.upper()}")
        inpainter = Inpainter(method=method, radius=3)

        cleaned = inpainter.inpaint_with_preprocessing(frame, mask)
        output_path = f'/tmp/demo_test/frame_cleaned_{method}.jpg'
        cv2.imwrite(output_path, cleaned)

        print(f"      ✅ Inpainting completato")

        # Crea confronto
        comparison = inpainter.create_comparison_image(frame, cleaned, mask)
        cv2.imwrite(f'/tmp/demo_test/comparison_{method}.jpg', comparison)
        print(f"      ✅ Confronto salvato")

    # Riepilogo
    print("\n" + "=" * 60)
    print("✅ DEMO COMPLETATA CON SUCCESSO!")
    print("=" * 60)
    print("\n📁 File generati in /tmp/demo_test/:")
    print("\n   Input:")
    print("   - frame_original.jpg       Frame con sottotitoli")
    print("   - frame_detected.jpg       Rilevamento OCR visualizzato")
    print("   - mask.jpg                 Maschera per inpainting")
    print("\n   Output (3 metodi):")
    print("   - frame_cleaned_telea.jpg  Risultato Telea")
    print("   - frame_cleaned_ns.jpg     Risultato Navier-Stokes")
    print("   - frame_cleaned_hybrid.jpg Risultato Hybrid")
    print("\n   Confronti:")
    print("   - comparison_telea.jpg     Prima/Dopo Telea")
    print("   - comparison_ns.jpg        Prima/Dopo NS")
    print("   - comparison_hybrid.jpg    Prima/Dopo Hybrid")

    print("\n💡 Prossimi passi:")
    print("   1. Visualizza i file generati")
    print("   2. Confronta i diversi metodi di inpainting")
    print("   3. Prova con un video reale usando: streamlit run app.py")

except Exception as e:
    print(f"\n❌ Errore durante il test: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "=" * 60)
