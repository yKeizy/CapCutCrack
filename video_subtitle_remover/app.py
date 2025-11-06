"""
Streamlit Web Interface for Video Subtitle Remover
"""

import streamlit as st
import os
import cv2
import numpy as np
from pathlib import Path
import tempfile
import time

from pipeline import SubtitleRemovalPipeline
from config import (
    APP_TITLE,
    APP_DESCRIPTION,
    SUPPORTED_FORMATS,
    MAX_VIDEO_SIZE_MB,
    UPLOAD_DIR,
    OUTPUT_DIR
)


# Page configuration
st.set_page_config(
    page_title=APP_TITLE,
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="expanded"
)


def save_uploaded_file(uploaded_file) -> str:
    """Save uploaded file to disk"""
    os.makedirs(UPLOAD_DIR, exist_ok=True)
    file_path = os.path.join(UPLOAD_DIR, uploaded_file.name)

    with open(file_path, "wb") as f:
        f.write(uploaded_file.getbuffer())

    return file_path


def format_file_size(size_bytes: int) -> str:
    """Format file size in human-readable format"""
    for unit in ['B', 'KB', 'MB', 'GB']:
        if size_bytes < 1024.0:
            return f"{size_bytes:.2f} {unit}"
        size_bytes /= 1024.0
    return f"{size_bytes:.2f} TB"


def display_video_info(info: dict):
    """Display video information"""
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("Risoluzione", f"{info['width']}x{info['height']}")
    with col2:
        st.metric("FPS", f"{info['fps']:.2f}")
    with col3:
        st.metric("Frame totali", info['frame_count'])
    with col4:
        st.metric("Durata", info['duration_str'])


def main():
    # Header
    st.title(APP_TITLE)
    st.markdown(APP_DESCRIPTION)
    st.markdown("---")

    # Sidebar settings
    with st.sidebar:
        st.header("⚙️ Impostazioni")

        # Language selection
        st.subheader("Lingue OCR")
        lang_options = {
            'Italiano': 'it',
            'Inglese': 'en',
            'Spagnolo': 'es',
            'Francese': 'fr',
            'Tedesco': 'de',
            'Portoghese': 'pt'
        }
        selected_langs = st.multiselect(
            "Seleziona le lingue dei sottotitoli",
            options=list(lang_options.keys()),
            default=['Italiano', 'Inglese']
        )
        languages = [lang_options[lang] for lang in selected_langs]

        # Inpainting method
        st.subheader("Metodo di rimozione")
        inpaint_method = st.selectbox(
            "Algoritmo di inpainting",
            options=['telea', 'ns', 'hybrid'],
            help="Telea: veloce, buono per regioni piccole\n"
                 "NS: più lento, migliore per regioni grandi\n"
                 "Hybrid: combina entrambi i metodi"
        )

        # Processing options
        st.subheader("Opzioni di elaborazione")
        use_gpu = st.checkbox(
            "Usa GPU (se disponibile)",
            value=False,
            help="Accelera il riconoscimento OCR"
        )

        skip_frames = st.number_input(
            "Elabora ogni N frame",
            min_value=1,
            max_value=10,
            value=1,
            help="1 = elabora tutti i frame, 2 = salta un frame, ecc."
        )

        # Manual region selection
        st.subheader("Regione personalizzata")
        use_manual_region = st.checkbox(
            "Seleziona regione manualmente",
            value=False,
            help="Elabora solo una regione specifica del video"
        )

        st.markdown("---")
        st.markdown("### ℹ️ Informazioni")
        st.markdown("""
        **Come funziona:**
        1. Carica il tuo video
        2. Visualizza l'anteprima
        3. Avvia l'elaborazione
        4. Scarica il risultato

        **Formati supportati:**
        MP4, MOV, AVI, MKV, FLV, WMV
        """)

    # Main content
    uploaded_file = st.file_uploader(
        "📁 Carica il tuo video",
        type=['mp4', 'mov', 'avi', 'mkv', 'flv', 'wmv'],
        help=f"Dimensione massima: {MAX_VIDEO_SIZE_MB} MB"
    )

    if uploaded_file is not None:
        # Check file size
        file_size = len(uploaded_file.getvalue())
        file_size_mb = file_size / (1024 * 1024)

        st.info(f"📊 File caricato: {uploaded_file.name} ({format_file_size(file_size)})")

        if file_size_mb > MAX_VIDEO_SIZE_MB:
            st.error(f"❌ Il file è troppo grande! Dimensione massima: {MAX_VIDEO_SIZE_MB} MB")
            return

        # Save file
        with st.spinner("Caricamento in corso..."):
            video_path = save_uploaded_file(uploaded_file)

        # Initialize pipeline
        try:
            pipeline = SubtitleRemovalPipeline(
                video_path=video_path,
                languages=languages,
                inpaint_method=inpaint_method,
                gpu=use_gpu
            )

            # Display video info
            st.subheader("📹 Informazioni video")
            video_info = pipeline.get_video_info()
            display_video_info(video_info)

            # Original video preview
            st.subheader("🎥 Video originale")
            st.video(video_path)

            # Detection preview
            st.subheader("🔍 Anteprima rilevamento sottotitoli")

            with st.spinner("Analisi dei frame..."):
                preview_frames = pipeline.preview_detection(num_frames=3)

            cols = st.columns(3)
            for i, frame in enumerate(preview_frames):
                with cols[i]:
                    # Convert BGR to RGB for display
                    frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                    st.image(frame_rgb, caption=f"Frame {i + 1}", use_container_width=True)

            # Inpainting preview
            st.subheader("✨ Anteprima rimozione")

            with st.spinner("Generazione anteprima..."):
                inpaint_previews = pipeline.preview_inpainting(num_frames=2)

            for i, preview in enumerate(inpaint_previews):
                st.markdown(f"**Frame di esempio {i + 1}**")

                col1, col2 = st.columns(2)

                with col1:
                    st.markdown("*Prima*")
                    original_rgb = cv2.cvtColor(preview['original'], cv2.COLOR_BGR2RGB)
                    st.image(original_rgb, use_container_width=True)

                with col2:
                    st.markdown("*Dopo*")
                    inpainted_rgb = cv2.cvtColor(preview['inpainted'], cv2.COLOR_BGR2RGB)
                    st.image(inpainted_rgb, use_container_width=True)

            # Manual region selection
            manual_region = None
            if use_manual_region:
                st.subheader("📐 Selezione regione personalizzata")

                col1, col2 = st.columns(2)
                with col1:
                    region_x = st.number_input("X (pixel)", min_value=0, max_value=video_info['width'], value=0)
                    region_width = st.number_input("Larghezza", min_value=1, max_value=video_info['width'], value=video_info['width'])

                with col2:
                    region_y = st.number_input("Y (pixel)", min_value=0, max_value=video_info['height'], value=int(video_info['height'] * 0.8))
                    region_height = st.number_input("Altezza", min_value=1, max_value=video_info['height'], value=int(video_info['height'] * 0.2))

                manual_region = (region_x, region_y, region_width, region_height)

                st.info(f"Regione selezionata: {region_x},{region_y} - {region_width}x{region_height}")

            # Process button
            st.markdown("---")
            st.subheader("🚀 Elaborazione")

            if st.button("▶️ Rimuovi sottotitoli", type="primary", use_container_width=True):
                progress_bar = st.progress(0)
                status_text = st.empty()

                def update_progress(progress, status):
                    progress_bar.progress(progress)
                    status_text.text(status)

                try:
                    start_time = time.time()

                    with st.spinner("Elaborazione in corso..."):
                        if manual_region:
                            output_path = pipeline.process_region_only(
                                region=manual_region,
                                progress_callback=update_progress
                            )
                        else:
                            output_path = pipeline.process_video(
                                progress_callback=update_progress,
                                skip_frames=skip_frames
                            )

                    elapsed_time = time.time() - start_time

                    st.success(f"✅ Video elaborato con successo in {elapsed_time:.1f} secondi!")

                    # Display result
                    st.subheader("🎉 Risultato")

                    col1, col2 = st.columns([2, 1])

                    with col1:
                        st.video(output_path)

                    with col2:
                        st.markdown("### 📥 Download")

                        with open(output_path, "rb") as f:
                            video_bytes = f.read()

                        st.download_button(
                            label="⬇️ Scarica video",
                            data=video_bytes,
                            file_name=os.path.basename(output_path),
                            mime="video/mp4",
                            use_container_width=True
                        )

                        output_size = os.path.getsize(output_path)
                        st.metric("Dimensione file", format_file_size(output_size))

                    # Cleanup
                    pipeline.cleanup()

                except Exception as e:
                    st.error(f"❌ Errore durante l'elaborazione: {str(e)}")
                    pipeline.cleanup()

        except Exception as e:
            st.error(f"❌ Errore nell'apertura del video: {str(e)}")

    else:
        # Show welcome message
        st.info("👆 Carica un video per iniziare")

        # Show example
        with st.expander("📖 Guida rapida"):
            st.markdown("""
            ### Come usare l'applicazione

            1. **Carica il video**: Clicca su "Carica il tuo video" e seleziona un file
            2. **Configura le impostazioni**: Usa la barra laterale per:
               - Selezionare le lingue dei sottotitoli
               - Scegliere il metodo di rimozione
               - Configurare opzioni avanzate
            3. **Visualizza l'anteprima**: Controlla il rilevamento dei sottotitoli
            4. **Avvia l'elaborazione**: Clicca su "Rimuovi sottotitoli"
            5. **Scarica il risultato**: Una volta completato, scarica il video pulito

            ### Consigli per risultati migliori

            - Usa video con buona qualità
            - Seleziona le lingue corrette dei sottotitoli
            - Per sottotitoli piccoli, usa il metodo "Telea"
            - Per sottotitoli grandi, usa "NS" o "Hybrid"
            - Se il video è lungo, considera di elaborare ogni 2-3 frame per velocizzare

            ### Limitazioni

            - Dimensione massima: 500 MB
            - Funziona meglio con sottotitoli statici e ben definiti
            - L'elaborazione può richiedere tempo per video lunghi
            """)


if __name__ == "__main__":
    main()
