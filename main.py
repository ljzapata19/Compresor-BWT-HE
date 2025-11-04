"""
Programa principal para compresión y descompresión BWT + Huffman.
"""

import argparse
import sys
import os

from src.compressor import BwtHuffmanCompressor
from src.decompressor import BwtHuffmanDecompressor

def main():
    """Función principal que maneja la línea de comandos."""

    parser = argparse.ArgumentParser(description='Compresor BWT + Huffman Estático')
    parser.add_argument('accion', choices=['comprimir', 'descomprimir'], help='Acción a realizar')
    parser.add_argument('entrada', help='Archivo de entrada')
    parser.add_argument('salida', help='Archivo de salida')
    args = parser.parse_args()

    # Verificar que el archivo de entrada existe
    if not os.path.exists(args.entrada):
        print(f"Error: El archivo {args.entrada} no existe.")
        sys.exit(1)

    try:
        if args.accion == 'comprimir':
            compressor = BwtHuffmanCompressor()
            compressor.compress(args.entrada, args.salida)

        elif args.accion == 'descomprimir':
            decompressor = BwtHuffmanDecompressor()
            decompressor.decompress(args.entrada, args.salida)

    except (OSError, ValueError) as e:
        print(f"Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
