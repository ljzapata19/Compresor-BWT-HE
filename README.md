# Compresor BWT + Huffman Estático

Un compresor de archivos de texto que implementa el algoritmo **Burrows-Wheeler Transform (BWT)** seguido de **codificación Huffman estática** para lograr alta compresión en textos redundantes.

##  Características

- **Transformada BWT**: Agrupa caracteres similares para mejorar la compresión
- **Huffman Estático**: Codificación óptima basada en frecuencias
- **Pérdida cero**: Recuperación exacta del archivo original
- **Interfaz CLI**: Fácil de usar desde línea de comandos
- **Eficiente**: Optimizado para textos de tamaño medio a grande

##  Instalación

```bash
# Clonar el repositorio
git clone https://github.com/tu-usuario/bwt-huffman-compressor.git
cd bwt-huffman-compressor

# No se requieren dependencias externas
# Solo Python 3.6 o superior
```

##  Uso

###  Compresión

```bash
python main.py comprimir archivo_entrada.txt archivo_comprimido.bwt.huff
```

###  Descompresión

```bash
python main.py descomprimir archivo_comprimido.bwt.huff archivo_descomprimido.txt
```
## Estructura del Proyecto
bwt-huffman-compressor/
├── ejemplos/       #Carpeta con archivos .txt
│   ├── ...
├── src/
│   ├── compressor.py      # Módulo de compresión
│   ├── decompressor.py    # Módulo de descompresión
│   └── utils.py           # Utilidades BWT y manejo de bits
├── archivo.txt 
├── archivo_comprimido.bwt.huff
├── archivo_descomprimido.txt
├── main.py               # Programa principal
└── README.md

## Ejemplo Práctico
```bash
# Comprimir
python main.py comprimir archivo.txt archivo_comprimido.bwt.huf

# Descomprimir
python main.py descomprimir archivo_comprimido.bwt.huff archivo_descomprimido.txt

# Verificar integridad (Windows)
fc archivo.txt archivo_descomprimido.txt
```
## Ejemplo de Resultados
```bash
python main.py comprimir archivo.txt archivo_comprimido.bwt.huff
```
Comprimiendo archivo.txt -> archivo_comprimido.bwt.huff
Texto original: 6944 caracteres
Tamaño original en disco: 7212 bytes
Aplicando transformada BWT...
BWT completado. Posición original: 1480
Comprimiendo con Huffman...
Compresión completada:
  Tamaño original: 7212 bytes
  Tamaño comprimido: 3993 bytes
  Ratio de compresión: 44.63%
```bash
python main.py descomprimir archivo_comprimido.bwt.huff archivo_descomprimido.txt
```
Descomprimiendo archivo_comprimido.bwt.huff -> archivo_descomprimido.txt
Posición BWT leída: 1480
Reconstruyendo árbol de Huffman...
Leyendo texto codificado...
Decodificando texto...
Aplicando BWT inversa...
Escribiendo archivo descomprimido...
Descompresión completada exitosamente!
  Tamaño comprimido: 3993 bytes
  Tamaño descomprimido: 7212 bytes
```bash
fc archivo.txt archivo_descomprimido.txt
```
Comparando archivos archivo.txt y ARCHIVO_DESCOMPRIMIDO.TXT
FC: no se han encontrado diferencias
```
##Autores
Grupo 7:
- Rocio Heredia
- Francisco Tejada
- Lourdes Zapata