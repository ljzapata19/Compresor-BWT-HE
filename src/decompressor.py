"""
Módulo descompresor que implementa la inversa de BWT + Huffman.
"""


import os
from src.utils import bwt_inverse_fast, BitReader


class HuffmanNode:
    """Nodo para el árbol de Huffman."""

    def __init__(self, char, freq):
        self.char = char
        self.freq = freq
        self.left = None
        self.right = None


class HuffmanDecompressor:
    """Descompresor Huffman estático."""

    def __init__(self):
        self.reverse_mapping = {}

    def deserialize_tree(self, reader):

        """Deserializa el árbol de Huffman desde el archivo comprimido."""

        bit = reader.read_bit()
        if bit == -1:
            return None

        if bit == 1:  # Nodo hoja
            char_code = reader.read_bits(16)

            if char_code == -1:
                return None
            return HuffmanNode(chr(char_code), 0)

        else:  # Nodo interno
            node = HuffmanNode(None, 0)
            node.left = self.deserialize_tree(reader)
            node.right = self.deserialize_tree(reader)
            return node

    def build_reverse_mapping(self, root, current_code=""):
        """Construye el mapeo inverso de códigos Huffman."""
        if root is None:
            return

        if root.char is not None:
            self.reverse_mapping[current_code] = root.char

        else:
            self.build_reverse_mapping(root.left, current_code + "0")
            self.build_reverse_mapping(root.right, current_code + "1")

    def remove_padding(self, padded_encoded_text):
        """Remueve el padding agregado durante la compresión."""
        padding_info = padded_encoded_text[:8]
        extra_padding = int(padding_info, 2)
        padded_encoded_text = padded_encoded_text[8:]
        if extra_padding > 0:
            encoded_text = padded_encoded_text[:-extra_padding]
        else:
            encoded_text = padded_encoded_text
        return encoded_text

    def decode_text(self, encoded_text):
        """Decodifica el texto usando el mapeo inverso."""
        current_code = ""
        decoded_text = ""
        for bit in encoded_text:
            current_code += bit
            if current_code in self.reverse_mapping:
                char = self.reverse_mapping[current_code]
                decoded_text += char
                current_code = ""
        return decoded_text


class BwtHuffmanDecompressor:
    """Descompresor principal que combina Huffman y BWT inversa."""
    def __init__(self):
        self.huffman = HuffmanDecompressor()

    def decompress(self, input_path, output_path):
        """
        Descomprime un archivo usando Huffman + BWT inversa.
        
        Args:
            input_path (str): Ruta del archivo comprimido
            output_path (str): Ruta del archivo descomprimido
        """
        print(f"Descomprimiendo {input_path} -> {output_path}")
        compressed_size = self.get_file_size(input_path)

        with BitReader(input_path) as reader:
            # Leer posición original de BWT
            original_pos = reader.read_bits(32)
            if original_pos == -1:
                raise ValueError("Archivo comprimido corrupto")
            print(f"Posición BWT leída: {original_pos}")
            # Reconstruir árbol de Huffman
            print("Reconstruyendo árbol de Huffman...")
            root = self.huffman.deserialize_tree(reader)
            self.huffman.build_reverse_mapping(root)
            # Leer texto codificado
            print("Leyendo texto codificado...")
            encoded_text = ""

            while True:
                byte = reader.read_bits(8)
                if byte == -1:
                    break
                #encoded_text += "{0:08b}".format(byte)
                encoded_text += f"{byte:08b}"

            # Remover padding y decodificar
            print("Decodificando texto...")
            encoded_text = self.huffman.remove_padding(encoded_text)
            bwt_text = self.huffman.decode_text(encoded_text)

            # Aplicar BWT inversa
            print("Aplicando BWT inversa...")
            #original_text = bwt_inverse(bwt_text, original_pos)
            original_text = bwt_inverse_fast(bwt_text, original_pos)

            # Escribir archivo descomprimido
            print("Escribiendo archivo descomprimido...")
            with open(output_path, 'w', encoding='utf-8') as file:
                file.write(original_text)

        # Obtener tamaño real del archivo descomprimido
        decompressed_size = self.get_file_size(output_path)
        print("Descompresión completada exitosamente!")
        print(f"  Tamaño comprimido: {compressed_size} bytes")
        print(f"  Tamaño descomprimido: {decompressed_size} bytes")

    def get_file_size(self, filepath):
        """Obtiene el tamaño de un archivo en bytes."""
        return os.path.getsize(filepath)
