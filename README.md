# 📊 Gas Sales Analyzer

**Analizador de Ventas de Gas** - Una aplicación de escritorio desarrollada en Python con Tkinter para el análisis completo de datos de ventas de gas LP.

## 🎯 Descripción

Gas Sales Analyzer es una herramienta profesional diseñada para analizar y procesar datos de ventas de estaciones de gas. La aplicación permite importar archivos Excel (.xlsx) y realizar diversos tipos de análisis estadísticos y de control sobre las ventas, incluyendo análisis de IVA, formas de pago, errores en datos, control de inventarios y mucho más.

## ✨ Características Principales

### 🔧 Funcionalidades de Análisis
- **Análisis de IVA**: Verificación y cálculo de impuestos aplicados
- **Análisis de Errores**: Detección automática de inconsistencias en los datos
- **Formas de Pago**: Análisis detallado de métodos de pago utilizados
- **Análisis de Facturas**: Revisión y validación de datos de facturación
- **Análisis de Servicios**: Evaluación de tipos y cantidades de servicios
- **Control de Ventas**: Monitoreo y seguimiento de ventas por período
- **Análisis de Tipos de Venta**: Categorización y análisis de diferentes tipos de venta
- **Kilos por Estaciones**: Control de inventario y distribución por estación

### 🎨 Interfaz de Usuario
- **Múltiples Temas**: 12 temas diferentes (6 oscuros y 6 claros)
- **Temas Aleatorios**: Selección automática de temas
- **Interfaz Intuitiva**: Menús organizados y fácil navegación
- **Configuración Flexible**: Mapeo personalizable de columnas Excel

### 🔒 Seguridad
- **Sistema de Login**: Autenticación con datos cifrados
- **Configuración Segura**: Almacenamiento encriptado de credenciales

## 🛠️ Instalación

### Prerrequisitos
- Python 3.13+
- pipenv (recomendado)

### Opción 1: Instalación con pipenv (Recomendado)

1. **Clonar el repositorio**:
   ```bash
   git clone <url-del-repositorio>
   cd gas-sales-analyzer
   ```

2. **Instalar pipenv** (si no lo tienes instalado):
   ```bash
   pip install pipenv
   ```

3. **Instalar dependencias**:
   ```bash
   pipenv install
   ```

4. **Activar el entorno virtual**:
   ```bash
   pipenv shell
   ```

5. **Ejecutar la aplicación**:
   ```bash
   python main.py
   ```

### Opción 2: Instalación con pip tradicional

1. **Clonar el repositorio**:
   ```bash
   git clone <url-del-repositorio>
   cd gas-sales-analyzer
   ```

2. **Crear entorno virtual** (recomendado):
   ```bash
   python -m venv venv
   source venv/bin/activate  # En Windows: venv\Scripts\activate
   ```

3. **Instalar dependencias**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Ejecutar la aplicación**:
   ```bash
   python main.py
   ```

## 📦 Dependencias Principales

- **pandas**: Manipulación y análisis de datos
- **openpyxl**: Lectura y escritura de archivos Excel
- **cryptocode**: Cifrado de datos sensibles
- **pandastable**: Visualización de tablas de datos
- **python-dotenv**: Manejo de variables de entorno
- **pyinstaller**: Compilación a ejecutable

## 🚀 Uso

### Primera Configuración

1. **Iniciar la aplicación**: Al ejecutar por primera vez, se creará automáticamente un archivo `setting.config`

2. **Configurar Login**: Establecer credenciales de acceso en el sistema

3. **Configurar Columnas**: Mapear las columnas del archivo Excel con los campos del sistema:
   - Nota de Entrega
   - Descripción del Distribuidor
   - Precio de Venta
   - Venta Final a Facturar
   - Y muchos más campos configurables...

### Importar Datos

1. **Archivo → Abrir**: Seleccionar archivo Excel (.xlsx)
2. **Configurar hoja**: Especificar nombre de hoja y fila de inicio de encabezados
3. **Validar datos**: El sistema verificará la compatibilidad de las columnas

### Realizar Análisis

Utiliza el menú **Herramientas** para acceder a los diferentes tipos de análisis:

- **Analizar IVA**: Verificación de cálculos de impuestos
- **Analizar errores**: Detección de inconsistencias
- **Forma de pago**: Análisis de métodos de pago
- **Analizar facturas**: Revisión de datos de facturación
- **Control de ventas**: Monitoreo de ventas
- **Y más...**

## 🎨 Personalización

### Temas Disponibles

#### Temas Oscuros
- Púrpura oscuro
- Azul oscuro
- Gris oscuro
- Olivo oscuro
- Pizarra oscuro
- Rojo oscuro

#### Temas Claros
- Azul claro
- Salmón claro
- Rosa claro
- Amarillo claro
- Verde claro
- Melón claro

## 📁 Estructura del Proyecto

```
gas-sales-analyzer/
├── main.py                 # Archivo principal de la aplicación
├── main.spec               # Configuración de PyInstaller
├── compile.bat             # Script de compilación automática
├── controllers/            # Controladores de la aplicación
│   ├── base.py            # Controlador base
│   ├── setting.py         # Configuración
│   ├── analyze_vat.py     # Análisis de IVA
│   ├── find_errors.py     # Detección de errores
│   └── ...                # Otros controladores
├── models/                 # Modelos de datos
│   ├── file.py            # Manejo de archivos
│   ├── types/             # Definiciones de tipos
│   └── ...                # Otros modelos
├── interfaces/             # Interfaces de usuario
├── resources/              # Recursos y archivos de ejemplo
├── assets/                 # Recursos estáticos
│   └── favicon.ico        # Icono de la aplicación
├── dist/                   # Ejecutables compilados
├── Pipfile                 # Dependencias pipenv
├── requirements.txt        # Dependencias pip
└── setting.config          # Configuración de la aplicación
```

## 🔧 Compilación a Ejecutable

### Opción 1: Script Automático (Recomendado)

El proyecto incluye un script de compilación automática `compile.bat` que facilita la creación del ejecutable:

```batch
# En Windows, ejecutar directamente:
compile.bat
```

Este script realizará automáticamente:
1. Instalación de pipenv (si no está instalado)
2. Instalación de todas las dependencias
3. Compilación a ejecutable con icono personalizado
4. Pausa para revisar posibles errores

### Opción 2: Compilación Manual

Para crear un ejecutable usando los parámetros específicos:

```bash
pipenv run pyinstaller --onefile --noconsole --icon="./assets/favicon.ico" main.py
```

**Parámetros de compilación:**
- `--onefile`: Crea un único archivo ejecutable
- `--noconsole`: Oculta la ventana de consola
- `--icon`: Usa el icono personalizado del proyecto

El ejecutable se generará en la carpeta `dist/`.

## 📊 Formato de Datos

La aplicación espera archivos Excel con las siguientes columnas (configurables):

- **# Nota Entreg.**: Número de nota de entrega
- **Descripción del Distribuidor**: Información del distribuidor
- **Precio de Venta**: Precio unitario
- **Vta. Final a Facturar**: Monto total a facturar
- **Forma de Pago**: Método de pago utilizado
- **% IVA**: Porcentaje de IVA aplicado
- **Kilos/Litros**: Cantidades vendidas
- **Y más campos según configuración...**

## 🤝 Contribución

1. Fork el proyecto
2. Crea una rama para tu feature (`git checkout -b feature/AmazingFeature`)
3. Commit tus cambios (`git commit -m 'Add some AmazingFeature'`)
4. Push a la rama (`git push origin feature/AmazingFeature`)
5. Abre un Pull Request

## 📝 Licencia

Este proyecto es de código abierto. Ver el archivo `LICENSE` para más detalles.

## 👨‍💻 Autor

**Mario Jesús Arias Hernández**

*Proyecto creado el 28 de julio de 2022*

## 📧 Soporte

Para soporte técnico o reportar bugs, por favor crea un issue en el repositorio del proyecto.
