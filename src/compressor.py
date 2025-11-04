"""
Módulo compresor que implementa BWT + Huffman Estático.
"""

import heapq
import collections
import os
from src.utils import bwt_transform, BitWriter


class HuffmanNode:
    """Nodo para el árbol de Huffman."""

    def __init__(self, char, freq):
        self.char = char
        self.freq = freq
        self.left = None
        self.right = None

    def __lt__(self, other):
        return self.freq < other.freq


class HuffmanCompressor:
    """Compresor Huffman estático."""

    def __init__(self):
        self.codes = {}
        self.reverse_mapping = {}

    def build_frequency_dict(self, text):
        """Construye el diccionario de frecuencias."""
        return collections.Counter(text)

    def build_heap(self, freq_dict):
        """Construye el heap de nodos de Huffman."""
        heap = []
        for char, freq in freq_dict.items():
            node = HuffmanNode(char, freq)
            heapq.heappush(heap, node)
        return heap

    def build_tree(self, heap):
        """Construye el árbol de Huffman."""
        while len(heap) > 1:
            node1 = heapq.heappop(heap)
            node2 = heapq.heappop(heap)

            merged = HuffmanNode(None, node1.freq + node2.freq)
            merged.left = node1
            merged.right = node2

            heapq.heappush(heap, merged)

        return heap[0] if heap else None

    def build_codes(self, root, current_code):
        """Construye los códigos Huffman recursivamente."""
        if root is None:
            return

        if root.char is not None:
            self.codes[root.char] = current_code
            self.reverse_mapping[current_code] = root.char
            return

        self.build_codes(root.left, current_code + "0")
        self.build_codes(root.right, current_code + "1")

    def get_encoded_text(self, text):
        """Codifica el texto usando los códigos Huffman."""
        encoded_text = ""
        for char in text:
            encoded_text += self.codes[char]
        return encoded_text

    def pad_encoded_text(self, encoded_text):
        """Rellena el texto codificado para que sea múltiplo de 8 bits."""
        extra_padding = 8 - len(encoded_text) % 8
        if extra_padding == 8:
            extra_padding = 0

        # Agregar padding
        encoded_text += "0" * extra_padding

        # Información del padding en 8 bits
        #"{0:08b}".format(extra_padding)
        padding_info = f"{extra_padding:08b}"
        encoded_text = padding_info + encoded_text

        return encoded_text

    def serialize_tree(self, node, writer):
        """Serializa el árbol de Huffman para incluirlo en el archivo comprimido."""
        if node is None:
            return

        if node.char is not None:
            writer.write_bit(1)  # Marcar como nodo hoja
            # Escribir el carácter (16 bits para soportar Unicode básico)
            char_code = ord(node.char)
            writer.write_bits(char_code, 16)
        else:
            writer.write_bit(0)  # Marcar como nodo interno
            self.serialize_tree(node.left, writer)
            self.serialize_tree(node.right, writer)


class BwtHuffmanCompressor:
    """Compresor principal que combina BWT y Huffman."""

    def __init__(self):
        self.huffman = HuffmanCompressor()

    def compress(self, input_path, output_path):
        """
        Comprime un archivo usando BWT + Huffman.
        
        Args:
            input_path (str): Ruta del archivo de entrada
            output_path (str): Ruta del archivo de salida comprimido
        """
        print(f"Comprimiendo {input_path} -> {output_path}")

        # OBTENER TAMAÑO ORIGINAL CORRECTO - LEER COMO BINARIO
        original_size = self.get_file_size(input_path)

        # Leer archivo de entrada como texto para procesamiento
        with open(input_path, 'r', encoding='utf-8') as file:
            text = file.read()

        print(f"Texto original: {len(text)} caracteres")
        print(f"Tamaño original en disco: {original_size} bytes")

        # Aplicar BWT
        print("Aplicando transformada BWT...")
        bwt_text, original_pos = bwt_transform(text)
        print(f"BWT completado. Posición original: {original_pos}")

        # Comprimir con Huffman
        print("Comprimiendo con Huffman...")

        # Construir árbol de Huffman
        freq_dict = self.huffman.build_frequency_dict(bwt_text)
        heap = self.huffman.build_heap(freq_dict)
        root = self.huffman.build_tree(heap)
        self.huffman.build_codes(root, "")

        # Codificar texto
        encoded_text = self.huffman.get_encoded_text(bwt_text)
        padded_encoded_text = self.huffman.pad_encoded_text(encoded_text)

        # Escribir archivo comprimido
        with BitWriter(output_path) as writer:
            # Escribir posición original de BWT (4 bytes)
            writer.write_bits(original_pos, 32)

            # Escribir árbol de Huffman
            self.huffman.serialize_tree(root, writer)

            # Escribir texto codificado
            for i in range(0, len(padded_encoded_text), 8):
                byte = padded_encoded_text[i:i+8]
                writer.write_bits(int(byte, 2), 8)

        # Calcular ratio de compresión
        compressed_size = self.get_file_size(output_path)
        compression_ratio = (1 - compressed_size / original_size) * 100

        print("Compresión completada:")
        print(f"  Tamaño original: {original_size} bytes")
        print(f"  Tamaño comprimido: {compressed_size} bytes")
        print(f"  Ratio de compresión: {compression_ratio:.2f}%")

    def get_file_size(self, filepath):
        """Obtiene el tamaño de un archivo en bytes."""
        return os.path.getsize(filepath)
