"""
Demo VELOCE - Test inpainting senza OCR
"""

import cv2
import numpy as np

print("🚀 DEMO VELOCE - Video Subtitle Remover")
print("=" * 60)

# 1. Crea frame di test
print("\n1. Creazione frame con sottotitoli simulati...")
frame = np.zeros((720, 1280, 3), dtype=np.uint8)

# Sfondo gradiente colorato
for i in range(720):
    color = int(50 + i * 0.15)
    frame[i, :] = (color, color // 2, 100)

# Aggiungi forme (simula contenuto video)
cv2.rectangle(frame, (300, 200), (900, 500), (180, 100, 50), -1)
cv2.circle(frame, (640, 350), 80, (50, 150, 200), -1)
cv2.putText(frame, "VIDEO CONTENT", (400, 370),
            cv2.FONT_HERSHEY_SIMPLEX, 1.5, (255, 255, 255), 3)

# Aggiungi SOTTOTITOLI nella parte bassa
subtitle_bg = (0, 0, 0)
subtitle_text = "SOTTOTITOLI DA RIMUOVERE"
cv2.rectangle(frame, (200, 620), (1080, 680), subtitle_bg, -1)
cv2.putText(frame, subtitle_text, (240, 660),
            cv2.FONT_HERSHEY_SIMPLEX, 1.2, (255, 255, 255), 2)

print("   ✅ Frame creato (1280x720)")

# Salva originale
cv2.imwrite('/tmp/demo_original.jpg', frame)
print("   ✅ Salvato: /tmp/demo_original.jpg")

# 2. Crea mask manuale (simula l'OCR che rileva i sottotitoli)
print("\n2. Creazione mask per area sottotitoli...")
mask = np.zeros(frame.shape[:2], dtype=np.uint8)
# Maschera l'area dei sottotitoli (bottom region)
mask[620:680, 200:1080] = 255

cv2.imwrite('/tmp/demo_mask.jpg', mask)
print("   ✅ Mask creata (area bianca = da rimuovere)")
print("   ✅ Salvato: /tmp/demo_mask.jpg")

# 3. Applica inpainting - Metodo TELEA (veloce)
print("\n3. Rimozione sottotitoli con Inpainting TELEA...")
result_telea = cv2.inpaint(frame, mask, 3, cv2.INPAINT_TELEA)
cv2.imwrite('/tmp/demo_cleaned_telea.jpg', result_telea)
print("   ✅ TELEA completato")
print("   ✅ Salvato: /tmp/demo_cleaned_telea.jpg")

# 4. Applica inpainting - Metodo NS (migliore qualità)
print("\n4. Rimozione sottotitoli con Inpainting NS...")
result_ns = cv2.inpaint(frame, mask, 3, cv2.INPAINT_NS)
cv2.imwrite('/tmp/demo_cleaned_ns.jpg', result_ns)
print("   ✅ NS completato")
print("   ✅ Salvato: /tmp/demo_cleaned_ns.jpg")

# 5. Crea confronto side-by-side
print("\n5. Creazione confronto Prima/Dopo...")

# Prima (originale con evidenza mask)
mask_vis = cv2.cvtColor(mask, cv2.COLOR_GRAY2BGR)
mask_vis[mask > 0] = [0, 255, 0]  # Verde per area da rimuovere
before = cv2.addWeighted(frame, 0.7, mask_vis, 0.3, 0)

# Dopo (pulito)
after = result_ns

# Affianca le immagini
comparison = np.hstack([before, after])

# Aggiungi etichette
cv2.putText(comparison, 'PRIMA (con sottotitoli)', (20, 40),
            cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
cv2.putText(comparison, 'DOPO (rimossi)', (1300, 40),
            cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

cv2.imwrite('/tmp/demo_comparison.jpg', comparison)
print("   ✅ Confronto creato")
print("   ✅ Salvato: /tmp/demo_comparison.jpg")

# 6. Statistiche
print("\n" + "=" * 60)
print("📊 STATISTICHE")
print("=" * 60)
print(f"Frame size: {frame.shape[1]}x{frame.shape[0]} pixels")
print(f"Area sottotitoli: {np.sum(mask > 0):,} pixels")
print(f"Percentuale rimossa: {(np.sum(mask > 0) / (720*1280) * 100):.1f}%")

print("\n" + "=" * 60)
print("✅ DEMO COMPLETATA!")
print("=" * 60)

print("\n📁 FILE GENERATI in /tmp/:")
print("   1. demo_original.jpg      - Frame con sottotitoli")
print("   2. demo_mask.jpg          - Maschera (area da rimuovere)")
print("   3. demo_cleaned_telea.jpg - Risultato metodo TELEA")
print("   4. demo_cleaned_ns.jpg    - Risultato metodo NS")
print("   5. demo_comparison.jpg    - Confronto PRIMA/DOPO")

print("\n🎯 COME VISUALIZZARE I RISULTATI:")
print("   Usa questi comandi per vedere le immagini:\n")

files = [
    "demo_original.jpg",
    "demo_mask.jpg",
    "demo_cleaned_telea.jpg",
    "demo_cleaned_ns.jpg",
    "demo_comparison.jpg"
]

for f in files:
    print(f"   ls -lh /tmp/{f}")

print("\n💡 PROVA VERA:")
print("   Sul tuo PC installa l'app completa con:")
print("   1. cd video_subtitle_remover")
print("   2. ./setup.sh")
print("   3. streamlit run app.py")
print("   4. Carica un video reale e provala!")

print("\n" + "=" * 60)
