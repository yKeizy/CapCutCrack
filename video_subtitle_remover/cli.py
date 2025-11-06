#!/usr/bin/env python3
"""
Command Line Interface for Video Subtitle Remover
"""

import argparse
import sys
import os
from pathlib import Path

from pipeline import SubtitleRemovalPipeline
from modules import VideoProcessor


def main():
    parser = argparse.ArgumentParser(
        description='Rimuovi sottotitoli hardcoded dai video',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Esempi:
  # Uso base
  python cli.py input.mp4 -o output.mp4

  # Con lingue specifiche
  python cli.py input.mp4 -o output.mp4 -l it en es

  # Con metodo di inpainting personalizzato
  python cli.py input.mp4 -o output.mp4 -m hybrid

  # Elabora ogni 2 frame (più veloce)
  python cli.py input.mp4 -o output.mp4 -s 2

  # Solo anteprima (non elabora)
  python cli.py input.mp4 --preview-only

  # Con regione personalizzata
  python cli.py input.mp4 -o output.mp4 -r 0 800 1920 280
        """
    )

    parser.add_argument(
        'input',
        help='File video di input'
    )

    parser.add_argument(
        '-o', '--output',
        help='File video di output (default: <input>_no_subs.mp4)'
    )

    parser.add_argument(
        '-l', '--languages',
        nargs='+',
        default=['en', 'it'],
        help='Lingue per OCR (default: en it)'
    )

    parser.add_argument(
        '-m', '--method',
        choices=['telea', 'ns', 'hybrid'],
        default='telea',
        help='Metodo di inpainting (default: telea)'
    )

    parser.add_argument(
        '-s', '--skip-frames',
        type=int,
        default=1,
        help='Elabora ogni N frame (default: 1)'
    )

    parser.add_argument(
        '-r', '--region',
        nargs=4,
        type=int,
        metavar=('X', 'Y', 'WIDTH', 'HEIGHT'),
        help='Regione personalizzata da elaborare (x y width height)'
    )

    parser.add_argument(
        '--gpu',
        action='store_true',
        help='Usa GPU per OCR (se disponibile)'
    )

    parser.add_argument(
        '--preview-only',
        action='store_true',
        help='Mostra solo anteprima senza elaborare'
    )

    parser.add_argument(
        '--info',
        action='store_true',
        help='Mostra solo informazioni sul video'
    )

    parser.add_argument(
        '-v', '--verbose',
        action='store_true',
        help='Output dettagliato'
    )

    args = parser.parse_args()

    # Check input file
    if not os.path.exists(args.input):
        print(f"❌ Errore: File non trovato: {args.input}", file=sys.stderr)
        return 1

    # Show info only
    if args.info:
        try:
            processor = VideoProcessor(args.input)
            info = processor.get_video_info()

            print(f"\n📹 Informazioni Video: {args.input}")
            print(f"   Risoluzione: {info['width']}x{info['height']}")
            print(f"   FPS: {info['fps']:.2f}")
            print(f"   Frame totali: {info['frame_count']}")
            print(f"   Durata: {info['duration_str']}")
            print()

            return 0
        except Exception as e:
            print(f"❌ Errore: {e}", file=sys.stderr)
            return 1

    # Initialize pipeline
    try:
        print(f"🎬 Inizializzazione pipeline...")
        pipeline = SubtitleRemovalPipeline(
            video_path=args.input,
            output_path=args.output,
            languages=args.languages,
            inpaint_method=args.method,
            gpu=args.gpu
        )

        # Show video info
        info = pipeline.get_video_info()
        print(f"\n📹 Video: {args.input}")
        print(f"   Risoluzione: {info['width']}x{info['height']}")
        print(f"   FPS: {info['fps']:.2f}")
        print(f"   Durata: {info['duration_str']}")
        print(f"   Frame totali: {info['frame_count']}")
        print()

    except Exception as e:
        print(f"❌ Errore nell'inizializzazione: {e}", file=sys.stderr)
        return 1

    # Preview only
    if args.preview_only:
        print("🔍 Generazione anteprima rilevamento...")

        try:
            previews = pipeline.preview_detection(num_frames=3)
            print(f"✅ Generati {len(previews)} frame di anteprima")

            inpaint_previews = pipeline.preview_inpainting(num_frames=2)
            print(f"✅ Generati {len(inpaint_previews)} confronti prima/dopo")

            print("\nℹ️  Usa l'interfaccia web (streamlit run app.py) per visualizzare le anteprime")

            return 0

        except Exception as e:
            print(f"❌ Errore nella generazione anteprima: {e}", file=sys.stderr)
            return 1

    # Process video
    print(f"⚙️  Configurazione:")
    print(f"   Lingue OCR: {', '.join(args.languages)}")
    print(f"   Metodo inpainting: {args.method}")
    print(f"   Skip frames: {args.skip_frames}")
    if args.region:
        print(f"   Regione: x={args.region[0]}, y={args.region[1]}, "
              f"w={args.region[2]}, h={args.region[3]}")
    print()

    def progress_callback(progress, status):
        """Progress callback for CLI"""
        bar_length = 50
        filled = int(bar_length * progress)
        bar = '█' * filled + '░' * (bar_length - filled)
        percent = progress * 100

        print(f"\r{bar} {percent:.1f}% - {status}", end='', flush=True)

        if progress >= 1.0:
            print()  # New line when complete

    try:
        print("🚀 Avvio elaborazione...")
        print()

        if args.region:
            output_path = pipeline.process_region_only(
                region=tuple(args.region),
                progress_callback=progress_callback
            )
        else:
            output_path = pipeline.process_video(
                progress_callback=progress_callback,
                skip_frames=args.skip_frames
            )

        print()
        print(f"✅ Elaborazione completata!")
        print(f"📁 File salvato: {output_path}")

        # Show output file size
        output_size = os.path.getsize(output_path)
        size_mb = output_size / (1024 * 1024)
        print(f"📊 Dimensione: {size_mb:.2f} MB")
        print()

        # Cleanup
        pipeline.cleanup()

        return 0

    except KeyboardInterrupt:
        print("\n\n⚠️  Elaborazione interrotta dall'utente")
        pipeline.cleanup()
        return 130

    except Exception as e:
        print(f"\n❌ Errore durante l'elaborazione: {e}", file=sys.stderr)
        pipeline.cleanup()
        return 1


if __name__ == "__main__":
    sys.exit(main())
