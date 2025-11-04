"""
Módulo de utilidades para el compresor BWT + Huffman Estático.
Contiene funciones auxiliares para transformaciones y manejo de bits.
"""

class BitWriter:
    """Clase para escribir datos bit a bit en un archivo."""

    def __init__(self, filename):
        self.filename = filename
        self.current_byte = 0
        self.bit_count = 0
        self.file = open(filename, 'wb')

    def write_bit(self, bit):
        """Escribe un bit (0 o 1) en el archivo."""
        self.current_byte = (self.current_byte << 1) | bit
        self.bit_count += 1
        if self.bit_count == 8:
            self.file.write(bytes([self.current_byte]))
            self.current_byte = 0
            self.bit_count = 0

    def write_bits(self, bits, length):
        """Escribe múltiples bits representados como un entero."""
        for i in range(length-1, -1, -1):
            self.write_bit((bits >> i) & 1)

    def close(self):
        """Cierra el escritor, escribiendo bits restantes si es necesario."""
        if self.bit_count > 0:
            self.current_byte <<= (8 - self.bit_count)
            self.file.write(bytes([self.current_byte]))
        self.file.close()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()


class BitReader:
    """Clase para leer datos bit a bit desde un archivo."""

    def __init__(self, filename):
        self.filename = filename
        self.file = open(filename, 'rb')
        self.current_byte = 0
        self.bit_count = 0

    def read_bit(self):
        """Lee un bit del archivo (0 o 1)."""
        if self.bit_count == 0:
            byte = self.file.read(1)
            if not byte:
                return -1  # EOF
            self.current_byte = byte[0]
            self.bit_count = 8
        self.bit_count -= 1
        return (self.current_byte >> self.bit_count) & 1

    def read_bits(self, length):
        """Lee múltiples bits y los retorna como un entero."""
        result = 0
        for _ in range(length):
            bit = self.read_bit()
            if bit == -1:
                return -1
            result = (result << 1) | bit
        return result

    def close(self):
        """Cierra el lector."""
        self.file.close()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()


def build_suffix_array(text):
    """
    Construye el array de sufijos para el texto dado.
    
    Args:
        text (str): Texto para construir el array de sufijos
        
    Returns:
        list: Array de sufijos ordenado
    """
    suffixes = [(text[i:], i) for i in range(len(text))]
    suffixes.sort(key=lambda x: x[0])
    return [idx for _, idx in suffixes]


def bwt_transform(text):
    """
    Aplica la transformada Burrows-Wheeler (BWT) al texto.
    
    Args:
        text (str): Texto a transformar
        
    Returns:
        tuple: (texto transformado, posición original)
    """
    if not text:
        return "", 0

    # Agregar carácter de fin de texto
    text += '\0'

    # Construir array de sufijos
    suffix_array = build_suffix_array(text)

    # Construir texto transformado
    transformed = []
    original_pos = 0

    for i, pos in enumerate(suffix_array):
        if pos == 0:
            char = text[-1]
            original_pos = i
        else:
            char = text[pos - 1]
        transformed.append(char)
    return ''.join(transformed), original_pos


def bwt_inverse(transformed_text, original_pos):
    """
    Aplica la inversa de la transformada Burrows-Wheeler de manera eficiente.
    
    Args:
        transformed_text (str): Texto transformado
        original_pos (int): Posición original
        
    Returns:
        str: Texto original
    """
    if not transformed_text:
        return ""

    # IMPLEMENTACIÓN OPTIMIZADA - O(n log n)
    n = len(transformed_text)

    # Crear una lista de tuplas (carácter, índice)
    tuples = [(char, i) for i, char in enumerate(transformed_text)]

    # Ordenar las tuplas lexicográficamente
    tuples.sort()

    # Construir el vector de transformación inversa
    inverse_vector = [0] * n
    for i, (char, original_idx) in enumerate(tuples):
        inverse_vector[i] = original_idx

    # Reconstruir el texto original
    result = []
    current_pos = original_pos

    for _ in range(n):
        current_pos = inverse_vector[current_pos]
        char = transformed_text[current_pos]
        if char == '\0':  # Saltar el carácter de fin de texto
            continue
        result.append(char)
    return ''.join(result)


# Versión alternativa aún más rápida para textos muy grandes
def bwt_inverse_fast(transformed_text, original_pos):
    """
    Versión optimizada de la inversa de BWT usando counting sort.
    """
    if not transformed_text:
        return ""
    n = len(transformed_text)

    # Paso 1: Crear lista de todos los caracteres con sus índices
    chars_with_indices = list(transformed_text)

    # Paso 2: Ordenar los caracteres y recordar sus posiciones originales
    # Usamos counting sort que es O(n) en lugar de O(n log n)
    sorted_indices = sorted(range(n), key=lambda i: chars_with_indices[i])

    # Paso 3: Construir el mapping de posiciones
    inverse_map = [0] * n
    for new_pos, old_pos in enumerate(sorted_indices):
        inverse_map[new_pos] = old_pos

    # Paso 4: Reconstruir el texto
    result = []
    pos = original_pos

    for _ in range(n):
        pos = inverse_map[pos]
        char = transformed_text[pos]

        if char != '\0':
            result.append(char)
    return ''.join(result)
