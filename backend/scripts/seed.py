from datetime import UTC, datetime
from decimal import Decimal
from pathlib import Path

from argon2 import PasswordHasher
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.database import SessionLocal
from app.models import (
    Destino,
    Favorito,
    Opinion,
    Prestador,
    Servicio,
    Usuario,
)
from scripts.seed_images import generate_seed_image

ph = PasswordHasher()

DEMO_USERS = [
    {
        "nombre_completo": "Lucía Quispe Huamán",
        "email": "visitante@rutasvivas.pe",
        "password": "DemoUser2026!",
        "rol": "visitante",
    },
    {
        "nombre_completo": "Mateo Altamirano Rojas",
        "email": "prestador@rutasvivas.pe",
        "password": "DemoUser2026!",
        "rol": "prestador",
        "provider": {
            "nombre_comercial": "Apurímac Expediciones",
            "ruc_o_documento": "20604512389",
            "telefono_contacto": "+51 983 410 220",
            "email_contacto": "contacto@apurimacexpediciones.pe",
            "distrito": "Abancay",
            "direccion_referencia": "Jr. Lima 245, Abancay",
            "descripcion": "Guías oficiales de montaña, naturaleza y arqueología en Apurímac.",
        },
    },
    {
        "nombre_completo": "Elena Valenzuela Córdova",
        "email": "hospedaje@rutasvivas.pe",
        "password": "DemoUser2026!",
        "rol": "prestador",
        "provider": {
            "nombre_comercial": "Killa Wasi Lodge",
            "ruc_o_documento": "10429876541",
            "telefono_contacto": "+51 983 552 104",
            "email_contacto": "reservas@killawasilodge.pe",
            "distrito": "Tamburco",
            "direccion_referencia": "Av. Garcilaso s/n, camino a Ampay, Tamburco",
            "descripcion": "Hospedaje ecológico familiar con vista al nevado Ampay.",
        },
    },
    {
        "nombre_completo": "Carlos Mendoza Ccahuana",
        "email": "sabores@rutasvivas.pe",
        "password": "DemoUser2026!",
        "rol": "prestador",
        "provider": {
            "nombre_comercial": "Fogón de Pachachaca",
            "ruc_o_documento": "10451122334",
            "telefono_contacto": "+51 983 712 889",
            "email_contacto": "hola@fogonpachachaca.pe",
            "distrito": "Abancay",
            "direccion_referencia": "Av. Arenas 180, Abancay",
            "descripcion": "Cocina tradicional apurimeña y experiencias gastronómicas locales.",
        },
    },
    {
        "nombre_completo": "Administración Rutas Vivas",
        "email": "admin@rutasvivas.pe",
        "password": "AdminRutas2026!",
        "rol": "admin",
    },
]

DESTINOS_APURIMAC = [
    {
        "slug": "santuario-nacional-ampay",
        "nombre": "Santuario Nacional de Ampay",
        "distrito": "Tamburco",
        "provincia": "Abancay",
        "categoria": "naturaleza",
        "descripcion_corta": "Área natural protegida famosa por su bosque de intimpa y lagunas altoandinas.",
        "descripcion": (
            "Ubicado en las faldas del nevado Ampay, este santuario protege uno de los últimos "
            "bosques nativos de intimpa (Podocarpus glomeratus) del Perú, junto a las lagunas "
            "Angascocha y Uspaccocha y senderos de avistamiento de aves andinas."
        ),
        "nivel_presupuesto": "bajo",
        "precio_referencial_min": Decimal("15.00"),
        "precio_referencial_max": Decimal("45.00"),
        "duracion_sugerida_horas": 4,
        "horario_referencial": "08:00 - 16:00 (sujeto a control de SERNANP)",
        "disponibilidad_referencial": "Todo el año; temporada seca ideal de mayo a octubre",
        "tiempo_traslado_desde_abancay": "20 a 30 min en auto desde la plaza de Abancay",
        "traslado_es_estimacion": True,
        "latitud": Decimal("-13.599444"),
        "longitud": Decimal("-72.866944"),
        "etiquetas": ["naturaleza", "trekking", "bosque", "fotografia", "familia"],
        "recomendaciones_practicas": [
            "Llevar casaca impermeable y calzado con buen agarre.",
            "Confirmar tarifa de ingreso actualizada en el puesto de control SERNANP.",
            "Iniciar la caminata temprano para evitar neblina vespertina.",
        ],
        "fuente": "SERNANP / DIRCETUR Apurímac (catálogo demo)",
    },
    {
        "slug": "conjunto-arqueologico-saywite",
        "nombre": "Conjunto Arqueológico de Saywite",
        "distrito": "Curahuasi",
        "provincia": "Abancay",
        "categoria": "arqueologia",
        "descripcion_corta": "Santuario inca célebre por su monolito tallado con representaciones hidráulicas y andinas.",
        "descripcion": (
            "Complejo ceremonial inca situado a más de 3,500 m s. n. m. Destaca la Piedra de "
            "Saywite, un bloque de granito esculpido con más de 200 figuras de terrazas, canales, "
            "felinos y geografía andina, acompañado de fuentes ceremoniales y andenería."
        ),
        "nivel_presupuesto": "bajo",
        "precio_referencial_min": Decimal("10.00"),
        "precio_referencial_max": Decimal("30.00"),
        "duracion_sugerida_horas": 2,
        "horario_referencial": "08:30 - 17:00",
        "disponibilidad_referencial": "Abierto todo el año",
        "tiempo_traslado_desde_abancay": "55 min por carretera asfaltada hacia Curahuasi",
        "traslado_es_estimacion": True,
        "latitud": Decimal("-13.547222"),
        "longitud": Decimal("-72.802778"),
        "etiquetas": ["cultura", "arqueologia", "historia", "inca", "familia"],
        "recomendaciones_practicas": [
            "Contratar orientación local en el ingreso para interpretar el monolito.",
            "Protector solar y sombrero recomendados por exposición en altura.",
        ],
        "fuente": "Ministerio de Cultura / DIRCETUR Apurímac (catálogo demo)",
    },
    {
        "slug": "puente-colonial-pachachaca",
        "nombre": "Puente Colonial y Valle del Pachachaca",
        "distrito": "Abancay",
        "provincia": "Abancay",
        "categoria": "cultura",
        "descripcion_corta": "Puente histórico del siglo XVII sobre el río Pachachaca rodeado de cañaverales.",
        "descripcion": (
            "Construido en piedra cal y canto durante la época virreinal, el Puente Pachachaca "
            "conecta las rutas tradicionales hacia Andahuaylas y Cusco. Su entorno ofrece clima "
            "cálido, miradores al río y paradas gastronómicas típicas."
        ),
        "nivel_presupuesto": "bajo",
        "precio_referencial_min": Decimal("0.00"),
        "precio_referencial_max": Decimal("25.00"),
        "duracion_sugerida_horas": 2,
        "horario_referencial": "Acceso libre diurno",
        "disponibilidad_referencial": "Todo el año",
        "tiempo_traslado_desde_abancay": "25 min desde el centro de Abancay",
        "traslado_es_estimacion": True,
        "latitud": Decimal("-13.662500"),
        "longitud": Decimal("-72.936944"),
        "etiquetas": ["cultura", "historia", "fotografia", "gastronomia"],
        "recomendaciones_practicas": [
            "Combinar la visita con un almuerzo campestre en la ruta del valle.",
            "Evitar acercarse a la ribera durante crecidas en temporada de lluvias.",
        ],
        "fuente": "DIRCETUR Apurímac (catálogo demo)",
    },
    {
        "slug": "mirador-taraccasa",
        "nombre": "Parque Ecológico Mirador Taraccasa",
        "distrito": "Abancay",
        "provincia": "Abancay",
        "categoria": "naturaleza",
        "descripcion_corta": "Balcón panorámico natural con vistas completas de la ciudad de Abancay y el valle.",
        "descripcion": (
            "Espacio recreativo y mirador en lo alto de Abancay donde se aprecia el valle entero, "
            "la silueta del nevado Ampay y áreas verdes ideales para paseos cortos de tarde."
        ),
        "nivel_presupuesto": "bajo",
        "precio_referencial_min": Decimal("5.00"),
        "precio_referencial_max": Decimal("15.00"),
        "duracion_sugerida_horas": 2,
        "horario_referencial": "08:00 - 18:00 (confirmar en feriados)",
        "disponibilidad_referencial": "Todo el año",
        "tiempo_traslado_desde_abancay": "15 min en taxi o movilidad local",
        "traslado_es_estimacion": True,
        "latitud": Decimal("-13.621111"),
        "longitud": Decimal("-72.883889"),
        "etiquetas": ["naturaleza", "mirador", "fotografia", "ciudad", "familia"],
        "recomendaciones_practicas": [
            "Visitar al atardecer para mejor luz sobre el valle de Abancay.",
        ],
        "fuente": "Municipalidad Provincial de Abancay (catálogo demo)",
    },
    {
        "slug": "aguas-termales-cconoc",
        "nombre": "Baños Termales de Cconoc",
        "distrito": "Curahuasi",
        "provincia": "Abancay",
        "categoria": "termal",
        "descripcion_corta": "Pozas termomedicinales a orillas del río Apurímac rodeadas de quebradas cálidas.",
        "descripcion": (
            "Complejo termal natural en el límite entre Apurímac y Cusco, famoso por sus aguas "
            "minerales ricas en sales que brotan junto al cañón del río Apurímac."
        ),
        "nivel_presupuesto": "moderado",
        "precio_referencial_min": Decimal("15.00"),
        "precio_referencial_max": Decimal("50.00"),
        "duracion_sugerida_horas": 4,
        "horario_referencial": "06:00 - 20:00 (horario referencial)",
        "disponibilidad_referencial": "Todo el año; mayor afluencia fines de semana",
        "tiempo_traslado_desde_abancay": "1 h 50 min por la vía Abancay - Curahuasi - Cconoc",
        "traslado_es_estimacion": True,
        "latitud": Decimal("-13.533333"),
        "longitud": Decimal("-72.583333"),
        "etiquetas": ["termal", "relax", "naturaleza", "familia"],
        "recomendaciones_practicas": [
            "Llevar ropa de baño, toalla, sandalias y bloqueador solar.",
            "Verificar estado de la carretera en época de lluvias (enero-marzo).",
        ],
        "fuente": "DIRCETUR Apurímac (catálogo demo)",
    },
    {
        "slug": "canon-apurimac-capitan-rumi",
        "nombre": "Cañón del Apurímac — Mirador Capitán Rumi",
        "distrito": "Curahuasi",
        "provincia": "Abancay",
        "categoria": "aventura",
        "descripcion_corta": "Imponente vista panorámica sobre uno de los cañones más profundos del mundo.",
        "descripcion": (
            "Mirador escénico en Curahuasi desde donde se observa el descenso vertiginoso del "
            "río Apurímac y los cerros tutelares que enmarcan el límite regional."
        ),
        "nivel_presupuesto": "moderado",
        "precio_referencial_min": Decimal("10.00"),
        "precio_referencial_max": Decimal("60.00"),
        "duracion_sugerida_horas": 2,
        "horario_referencial": "07:00 - 17:30",
        "disponibilidad_referencial": "Todo el año",
        "tiempo_traslado_desde_abancay": "1 h 25 min vía Curahuasi",
        "traslado_es_estimacion": True,
        "latitud": Decimal("-13.538000"),
        "longitud": Decimal("-72.696000"),
        "etiquetas": ["aventura", "naturaleza", "mirador", "fotografia"],
        "recomendaciones_practicas": [
            "Llevar cortaviento y agua; punto ideal para combinar con Saywite.",
        ],
        "fuente": "DIRCETUR Apurímac (catálogo demo)",
    },
    {
        "slug": "choquequirao-acceso-cachora",
        "nombre": "Ruta a Choquequirao — Acceso Cachora",
        "distrito": "San Pedro de Cachora",
        "provincia": "Abancay",
        "categoria": "arqueologia",
        "descripcion_corta": "Puerta apurimeña de acceso a la ciudadela inca de Choquequirao.",
        "descripcion": (
            "Desde el distrito de San Pedro de Cachora parte el sendero principal hacia el "
            "Parque Arqueológico de Choquequirao, atravesando el cañón del Apurímac con "
            "servicios locales de arrieros y guías."
        ),
        "nivel_presupuesto": "alto",
        "precio_referencial_min": Decimal("120.00"),
        "precio_referencial_max": Decimal("450.00"),
        "duracion_sugerida_horas": 12,
        "horario_referencial": "Salida recomendada 05:00 - 06:00",
        "disponibilidad_referencial": "Recomendado de abril a noviembre; requiere coordinación previa",
        "tiempo_traslado_desde_abancay": "1 h 30 min hasta Cachora",
        "traslado_es_estimacion": True,
        "latitud": Decimal("-13.516667"),
        "longitud": Decimal("-72.816667"),
        "etiquetas": ["arqueologia", "aventura", "trekking", "inca"],
        "recomendaciones_practicas": [
            "Coordinar guía oficial, arrieros y campamentos antes de iniciar la ruta.",
            "La travesía completa suele requerir de 3 a 4 días; desde Cachora se realizan también rutas cortas a miradores.",
        ],
        "fuente": "DIRCETUR Apurímac / Municipalidad de Cachora (catálogo demo)",
    },
    {
        "slug": "mirador-capuliyoc",
        "nombre": "Mirador de Capuliyoc",
        "distrito": "San Pedro de Cachora",
        "provincia": "Abancay",
        "categoria": "naturaleza",
        "descripcion_corta": "Espectacular mirador hacia el cañón del Apurímac y el nevado Padreyoc.",
        "descripcion": (
            "Punto de observación privilegiado en Cachora desde donde se divisa el sendero "
            "serpenteante hacia Choquequirao y las imponentes laderas del río Apurímac."
        ),
        "nivel_presupuesto": "moderado",
        "precio_referencial_min": Decimal("25.00"),
        "precio_referencial_max": Decimal("90.00"),
        "duracion_sugerida_horas": 4,
        "horario_referencial": "06:00 - 17:00",
        "disponibilidad_referencial": "Todo el año",
        "tiempo_traslado_desde_abancay": "1 h 55 min vía Cachora",
        "traslado_es_estimacion": True,
        "latitud": Decimal("-13.485000"),
        "longitud": Decimal("-72.838000"),
        "etiquetas": ["naturaleza", "mirador", "aventura", "fotografia"],
        "recomendaciones_practicas": [
            "Ideal para excursión de medio día o día completo sin hacer la caminata larga.",
        ],
        "fuente": "DIRCETUR Apurímac (catálogo demo)",
    },
    {
        "slug": "laguna-de-pacucha",
        "nombre": "Laguna de Pacucha",
        "distrito": "Pacucha",
        "provincia": "Andahuaylas",
        "categoria": "naturaleza",
        "descripcion_corta": "Hermosa laguna andina rodeada de totorales, paseos en bote y trucha fresca.",
        "descripcion": (
            "Situada a 3,125 m s. n. m., la Laguna de Pacucha es uno de los espejos de agua "
            "más emblemáticos de Andahuaylas. Ofrece paseos en bote artesanal, gastronomía a "
            "base de pejerrey y trucha, y cercanía al complejo de Sóndor."
        ),
        "nivel_presupuesto": "bajo",
        "precio_referencial_min": Decimal("15.00"),
        "precio_referencial_max": Decimal("60.00"),
        "duracion_sugerida_horas": 4,
        "horario_referencial": "07:00 - 17:30",
        "disponibilidad_referencial": "Todo el año",
        "tiempo_traslado_desde_abancay": "3 h 15 min hacia Andahuaylas - Pacucha",
        "traslado_es_estimacion": True,
        "latitud": Decimal("-13.607500"),
        "longitud": Decimal("-73.320833"),
        "etiquetas": ["naturaleza", "laguna", "gastronomia", "familia"],
        "recomendaciones_practicas": [
            "Confirmar disponibilidad de botes en el muelle local.",
            "Llevar abrigo para el viento de tarde.",
        ],
        "fuente": "DIRCETUR Apurímac / Subregión Chanka (catálogo demo)",
    },
    {
        "slug": "complejo-arqueologico-sondor",
        "nombre": "Complejo Arqueológico de Sóndor",
        "distrito": "Pacucha",
        "provincia": "Andahuaylas",
        "categoria": "arqueologia",
        "descripcion_corta": "Centro ceremonial Chanka-Inca y escenario del tradicional Sondor Raymi.",
        "descripcion": (
            "Construido sobre terrazas naturales con vista a la Laguna de Pacucha, Sóndor "
            "fue un centro sagrado de la cultura Chanka posteriormente integrado al Tawantinsuyo."
        ),
        "nivel_presupuesto": "bajo",
        "precio_referencial_min": Decimal("10.00"),
        "precio_referencial_max": Decimal("35.00"),
        "duracion_sugerida_horas": 3,
        "horario_referencial": "08:30 - 16:30",
        "disponibilidad_referencial": "Todo el año",
        "tiempo_traslado_desde_abancay": "3 h 25 min (20 min desde Andahuaylas)",
        "traslado_es_estimacion": True,
        "latitud": Decimal("-13.611944"),
        "longitud": Decimal("-73.298056"),
        "etiquetas": ["arqueologia", "cultura", "chanka", "historia"],
        "recomendaciones_practicas": [
            "Usar zapatillas cómodas para ascender hasta el sector Muyu Muyu.",
        ],
        "fuente": "Ministerio de Cultura / DIRCETUR Apurímac (catálogo demo)",
    },
    {
        "slug": "bosque-piedras-pampachiri",
        "nombre": "Bosque de Piedras de Pampachiri (Pankula)",
        "distrito": "Pampachiri",
        "provincia": "Andahuaylas",
        "categoria": "naturaleza",
        "descripcion_corta": "Formaciones volcánicas cónicas únicas a más de 3,600 m s. n. m.",
        "descripcion": (
            "Paisaje geológico formado por erosión de roca volcánica que crea torres y "
            "chimeneas naturales conocidas popularmente como la 'Aldea de los Pitufos'."
        ),
        "nivel_presupuesto": "moderado",
        "precio_referencial_min": Decimal("20.00"),
        "precio_referencial_max": Decimal("90.00"),
        "duracion_sugerida_horas": 4,
        "horario_referencial": "07:00 - 16:30",
        "disponibilidad_referencial": "Todo el año; clima frío altoandino",
        "tiempo_traslado_desde_abancay": "5 h vía Andahuaylas (2 h 30 min desde Andahuaylas)",
        "traslado_es_estimacion": True,
        "latitud": Decimal("-14.167222"),
        "longitud": Decimal("-73.553611"),
        "etiquetas": ["naturaleza", "fotografia", "aventura", "geologia"],
        "recomendaciones_practicas": [
            "Llevar ropa térmica, gorro y agua por la altitud (~3,600 m).",
        ],
        "fuente": "DIRCETUR Apurímac (catálogo demo)",
    },
    {
        "slug": "campanayocc-andahuaylas",
        "nombre": "Mirador y Santuario de Campanayocc",
        "distrito": "Andahuaylas",
        "provincia": "Andahuaylas",
        "categoria": "cultura",
        "descripcion_corta": "Mirador espiritual y arquitectónico sobre el valle del río Chumbao.",
        "descripcion": (
            "Santuario moderno de piedra tallada y mirador en lo alto de Andahuaylas que "
            "combina religiosidad popular, artesanía pétrea y vistas del valle."
        ),
        "nivel_presupuesto": "bajo",
        "precio_referencial_min": Decimal("5.00"),
        "precio_referencial_max": Decimal("20.00"),
        "duracion_sugerida_horas": 2,
        "horario_referencial": "07:00 - 18:00",
        "disponibilidad_referencial": "Todo el año",
        "tiempo_traslado_desde_abancay": "3 h hasta Andahuaylas + 15 min subida",
        "traslado_es_estimacion": True,
        "latitud": Decimal("-13.649444"),
        "longitud": Decimal("-73.383333"),
        "etiquetas": ["cultura", "mirador", "arquitectura", "familia"],
        "recomendaciones_practicas": [
            "Excelente parada corta antes o después de visitar Pacucha.",
        ],
        "fuente": "Municipalidad Provincial de Andahuaylas (catálogo demo)",
    },
    {
        "slug": "banos-termales-pincahuacho",
        "nombre": "Baños Termales de Pincahuacho",
        "distrito": "Chalhuanca",
        "provincia": "Aymaraes",
        "categoria": "termal",
        "descripcion_corta": "Aguas termales en el valle de Chalhuanca, ideales para descanso en ruta.",
        "descripcion": (
            "Fuentes termo-medicinales tradicionales ubicadas en la provincia de Aymaraes, "
            "apreciadas por viajeros y familias que recorren el corredor sur hacia Nasca."
        ),
        "nivel_presupuesto": "bajo",
        "precio_referencial_min": Decimal("10.00"),
        "precio_referencial_max": Decimal("30.00"),
        "duracion_sugerida_horas": 3,
        "horario_referencial": "06:30 - 19:00 (confirmar en sede)",
        "disponibilidad_referencial": "Todo el año",
        "tiempo_traslado_desde_abancay": "2 h 15 min hacia Chalhuanca",
        "traslado_es_estimacion": True,
        "latitud": Decimal("-14.294000"),
        "longitud": Decimal("-73.244000"),
        "etiquetas": ["termal", "relax", "familia"],
        "recomendaciones_practicas": [
            "Consultar horario de limpieza de pozas antes de acudir.",
        ],
        "fuente": "DIRCETUR Apurímac (catálogo demo)",
    },
    {
        "slug": "usno-de-curamba",
        "nombre": "Usno de Curamba y Qhapaq Ñan",
        "distrito": "Kishuará",
        "provincia": "Andahuaylas",
        "categoria": "arqueologia",
        "descripcion_corta": "Plataforma ceremonial inca y vestigios metalúrgicos sobre el Camino Inca.",
        "descripcion": (
            "Conjunto arqueológico ubicado en la ruta Abancay-Andahuaylas con un ushnu "
            "ceremonial de piedra labrada y tramos conservados del Qhapaq Ñan."
        ),
        "nivel_presupuesto": "bajo",
        "precio_referencial_min": Decimal("0.00"),
        "precio_referencial_max": Decimal("20.00"),
        "duracion_sugerida_horas": 2,
        "horario_referencial": "08:00 - 17:00",
        "disponibilidad_referencial": "Todo el año",
        "tiempo_traslado_desde_abancay": "2 h por carretera Abancay - Andahuaylas",
        "traslado_es_estimacion": True,
        "latitud": Decimal("-13.681944"),
        "longitud": Decimal("-73.133333"),
        "etiquetas": ["arqueologia", "cultura", "inca", "historia"],
        "recomendaciones_practicas": [
            "Parada estratégica en ruta entre Abancay y Andahuaylas.",
        ],
        "fuente": "Ministerio de Cultura (catálogo demo)",
    },
    {
        "slug": "ruta-gastronomica-abancay-anis",
        "nombre": "Circuito Cultural y Gastronómico del Valle de Abancay",
        "distrito": "Abancay",
        "provincia": "Abancay",
        "categoria": "gastronomia",
        "descripcion_corta": "Recorrido por sabores tradicionales: tallarín de casa, chicharrones y anisado.",
        "descripcion": (
            "Experiencia urbana y rural por mercados tradicionales, casonas y bodegas "
            "artesanales de caña y anís entre Abancay y Curahuasi."
        ),
        "nivel_presupuesto": "moderado",
        "precio_referencial_min": Decimal("35.00"),
        "precio_referencial_max": Decimal("95.00"),
        "duracion_sugerida_horas": 3,
        "horario_referencial": "10:00 - 16:00",
        "disponibilidad_referencial": "Sujeto a disponibilidad de cocinas y bodegas",
        "tiempo_traslado_desde_abancay": "Centro de Abancay y alrededores (10-30 min)",
        "traslado_es_estimacion": True,
        "latitud": Decimal("-13.633889"),
        "longitud": Decimal("-72.881389"),
        "etiquetas": ["gastronomia", "cultura", "ciudad", "familia"],
        "recomendaciones_practicas": [
            "Consultar alergias alimentarias y horarios de almuerzo directamente con el prestador.",
        ],
        "fuente": "DIRCETUR Apurímac / Prestadores locales (catálogo demo)",
    },
    {
        "slug": "catarata-pacchancca",
        "nombre": "Catarata de Pacchancca",
        "distrito": "Huancarama",
        "provincia": "Andahuaylas",
        "categoria": "naturaleza",
        "descripcion_corta": "Caída de agua rodeada de quebradas verdes y senderos rurales en Huancarama.",
        "descripcion": (
            "Atractivo natural poco masificado entre Abancay y Andahuaylas, ideal para "
            "caminatas cortas de ecoturismo y contacto con comunidades locales."
        ),
        "nivel_presupuesto": "bajo",
        "precio_referencial_min": Decimal("10.00"),
        "precio_referencial_max": Decimal("30.00"),
        "duracion_sugerida_horas": 3,
        "horario_referencial": "07:30 - 16:00",
        "disponibilidad_referencial": "Mayor caudal de diciembre a abril",
        "tiempo_traslado_desde_abancay": "1 h 45 min hacia Huancarama",
        "traslado_es_estimacion": True,
        "latitud": Decimal("-13.643000"),
        "longitud": Decimal("-73.084000"),
        "etiquetas": ["naturaleza", "aventura", "catarata", "ecoturismo"],
        "recomendaciones_practicas": [
            "Solicitar guía comunitario en Huancarama para ubicar el sendero seguro.",
        ],
        "fuente": "Municipalidad Distrital de Huancarama (catálogo demo)",
    },
]

SERVICIOS_DEMO = [
    {
        "provider_email": "prestador@rutasvivas.pe",
        "destino_slug": "santuario-nacional-ampay",
        "nombre": "Guiado Interpretativo en el Santuario Nacional de Ampay",
        "categoria": "guia",
        "distrito": "Tamburco",
        "descripcion": "Recorrido guiado de 4 horas por el bosque de intimpa y laguna Angascocha con enfoque en flora y aves.",
        "precio_referencial": Decimal("65.00"),
        "unidad_precio": "por persona",
        "horario_referencial": "Salidas 07:30 y 08:30 (confirmar cupos)",
        "disponibilidad_referencial": "Martes a domingo bajo coordinación previa",
        "fuente": "Apurímac Expediciones (dato de prueba)",
    },
    {
        "provider_email": "prestador@rutasvivas.pe",
        "destino_slug": "conjunto-arqueologico-saywite",
        "nombre": "Tour Cultural Saywite + Mirador del Cañón del Apurímac",
        "categoria": "guia",
        "distrito": "Curahuasi",
        "descripcion": "Interpretación histórica del monolito de Saywite y parada guiada en Capitán Rumi.",
        "precio_referencial": Decimal("85.00"),
        "unidad_precio": "por persona",
        "horario_referencial": "08:30 - 14:30",
        "disponibilidad_referencial": "Disponible todo el año previa confirmación",
        "fuente": "Apurímac Expediciones (dato de prueba)",
    },
    {
        "provider_email": "prestador@rutasvivas.pe",
        "destino_slug": "choquequirao-acceso-cachora",
        "nombre": "Expedición Guiada Mirador Capuliyoc y Ruta Choquequirao",
        "categoria": "guia",
        "distrito": "San Pedro de Cachora",
        "descripcion": "Acompañamiento técnico y cultural con guías locales acreditados desde Cachora.",
        "precio_referencial": Decimal("180.00"),
        "unidad_precio": "por grupo (hasta 4 personas)",
        "horario_referencial": "Salida 06:00",
        "disponibilidad_referencial": "Confirmar clima y disponibilidad con 48 h de anticipación",
        "fuente": "Apurímac Expediciones (dato de prueba)",
    },
    {
        "provider_email": "prestador@rutasvivas.pe",
        "destino_slug": "complejo-arqueologico-sondor",
        "nombre": "Circuito Histórico Sóndor y Laguna de Pacucha",
        "categoria": "experiencia",
        "distrito": "Pacucha",
        "descripcion": "Recorrido cultural sobre historia Chanka-Inca y paseo tradicional en la laguna.",
        "precio_referencial": Decimal("75.00"),
        "unidad_precio": "por persona",
        "horario_referencial": "09:00 - 14:00",
        "disponibilidad_referencial": "Fines de semana y feriados / previa reserva",
        "fuente": "Apurímac Expediciones (dato de prueba)",
    },
    {
        "provider_email": "hospedaje@rutasvivas.pe",
        "destino_slug": "santuario-nacional-ampay",
        "nombre": "Habitación Doble Vista al Ampay — Killa Wasi Lodge",
        "categoria": "hospedaje",
        "distrito": "Tamburco",
        "descripcion": "Alojamiento ecológico con desayuno andino incluido, agua caliente y salida directa hacia Ampay.",
        "precio_referencial": Decimal("140.00"),
        "unidad_precio": "por noche",
        "horario_referencial": "Check-in 13:00 / Check-out 11:00",
        "disponibilidad_referencial": "Sujeto a disponibilidad de habitaciones",
        "fuente": "Killa Wasi Lodge (dato de prueba)",
    },
    {
        "provider_email": "hospedaje@rutasvivas.pe",
        "destino_slug": "mirador-taraccasa",
        "nombre": "Bungalow Familiar Eco-Andino en Tamburco",
        "categoria": "hospedaje",
        "distrito": "Tamburco",
        "descripcion": "Cabaña acogedora para familias o grupos de hasta 4 viajeros con patio jardín.",
        "precio_referencial": Decimal("220.00"),
        "unidad_precio": "por noche",
        "horario_referencial": "Check-in 13:00 / Check-out 11:00",
        "disponibilidad_referencial": "Consultar disponibilidad para fines de semana",
        "fuente": "Killa Wasi Lodge (dato de prueba)",
    },
    {
        "provider_email": "hospedaje@rutasvivas.pe",
        "destino_slug": "laguna-de-pacucha",
        "nombre": "Estancia Rural Frente a Pacucha (Red Aliada)",
        "categoria": "hospedaje",
        "distrito": "Pacucha",
        "descripcion": "Hospedaje comunitario tranquilo con desayuno de quinua y queso artesanal.",
        "precio_referencial": Decimal("110.00"),
        "unidad_precio": "por noche",
        "horario_referencial": "Check-in 12:00 / Check-out 10:00",
        "disponibilidad_referencial": "Confirmar cupo directamente con el hospedaje",
        "fuente": "Killa Wasi Lodge / Red Rural (dato de prueba)",
    },
    {
        "provider_email": "sabores@rutasvivas.pe",
        "destino_slug": "ruta-gastronomica-abancay-anis",
        "nombre": "Almuerzo Tradicional Abanquino (Tallarín de Casa + Cuy)",
        "categoria": "restaurante",
        "distrito": "Abancay",
        "descripcion": "Menú regional preparado en fogón tradicional con insumos de chacra del valle de Abancay.",
        "precio_referencial": Decimal("38.00"),
        "unidad_precio": "por persona",
        "horario_referencial": "12:00 - 16:00",
        "disponibilidad_referencial": "Lunes a domingo",
        "fuente": "Fogón de Pachachaca (dato de prueba)",
    },
    {
        "provider_email": "sabores@rutasvivas.pe",
        "destino_slug": "puente-colonial-pachachaca",
        "nombre": "Experiencia de Cocina Viva y Anís de Curahuasi",
        "categoria": "experiencia",
        "distrito": "Abancay",
        "descripcion": "Taller participativo de preparación de tallarín artesanal y degustación cultural de anís.",
        "precio_referencial": Decimal("55.00"),
        "unidad_precio": "por persona",
        "horario_referencial": "15:00 - 17:30",
        "disponibilidad_referencial": "Viernes a domingo con confirmación previa",
        "fuente": "Fogón de Pachachaca (dato de prueba)",
    },
    {
        "provider_email": "sabores@rutasvivas.pe",
        "destino_slug": "laguna-de-pacucha",
        "nombre": "Festival de Trucha y Pejerrey a Orillas de Pacucha",
        "categoria": "restaurante",
        "distrito": "Pacucha",
        "descripcion": "Platos frescos preparados al momento con vista panorámica a la laguna.",
        "precio_referencial": Decimal("32.00"),
        "unidad_precio": "por persona",
        "horario_referencial": "11:30 - 16:30",
        "disponibilidad_referencial": "Todos los días",
        "fuente": "Fogón de Pachachaca (dato de prueba)",
    },
    {
        "provider_email": "prestador@rutasvivas.pe",
        "destino_slug": "aguas-termales-cconoc",
        "nombre": "Traslado Turístico Abancay - Saywite - Cconoc (Ida y Vuelta)",
        "categoria": "transporte",
        "distrito": "Curahuasi",
        "descripcion": "Movilidad turística compartida o privada con paradas panorámicas en el valle.",
        "precio_referencial": Decimal("90.00"),
        "unidad_precio": "por persona",
        "horario_referencial": "Salida 08:00 / Retorno 17:00 (estimación)",
        "disponibilidad_referencial": "Requiere mínimo de pasajeros o tarifa privada",
        "fuente": "Apurímac Expediciones (dato de prueba)",
    },
    {
        "provider_email": "prestador@rutasvivas.pe",
        "destino_slug": "bosque-piedras-pampachiri",
        "nombre": "Full Day Fotográfico Bosque de Piedras de Pampachiri",
        "categoria": "experiencia",
        "distrito": "Pampachiri",
        "descripcion": "Acompañamiento desde Andahuaylas para recorrer las formaciones volcánicas de Pankula.",
        "precio_referencial": Decimal("115.00"),
        "unidad_precio": "por persona",
        "horario_referencial": "06:30 - 16:30",
        "disponibilidad_referencial": "Sujeto a condiciones climáticas",
        "fuente": "Apurímac Expediciones (dato de prueba)",
    },
]


def seed_database(db: Session) -> dict[str, int]:
    """Puebla la base de datos de forma 100% idempotente con datos reales de Apurímac."""
    settings = get_settings()
    seed_img_dir = Path(settings.uploads_dir) / "seed"
    now = datetime.now(UTC)

    users_by_email: dict[str, Usuario] = {}
    providers_by_email: dict[str, Prestador] = {}

    for u_data in DEMO_USERS:
        user = db.scalar(select(Usuario).where(Usuario.email == u_data["email"]))
        if user is None:
            user = Usuario(
                nombre_completo=u_data["nombre_completo"],
                email=u_data["email"],
                password_hash=ph.hash(u_data["password"]),
                rol=u_data["rol"],
                activo=True,
            )
            db.add(user)
            db.flush()
        else:
            user.nombre_completo = u_data["nombre_completo"]
            user.rol = u_data["rol"]
        users_by_email[user.email] = user

        if "provider" in u_data:
            p_data = u_data["provider"]
            provider = db.scalar(select(Prestador).where(Prestador.usuario_id == user.id))
            if provider is None:
                provider = Prestador(
                    usuario_id=user.id,
                    nombre_comercial=p_data["nombre_comercial"],
                    ruc_o_documento=p_data["ruc_o_documento"],
                    telefono_contacto=p_data["telefono_contacto"],
                    email_contacto=p_data["email_contacto"],
                    distrito=p_data["distrito"],
                    direccion_referencia=p_data["direccion_referencia"],
                    descripcion=p_data["descripcion"],
                    consentimiento_publicacion=True,
                    fecha_consentimiento=now,
                    es_dato_de_prueba=True,
                )
                db.add(provider)
                db.flush()
            providers_by_email[user.email] = provider

    destinos_by_slug: dict[str, Destino] = {}
    for d_data in DESTINOS_APURIMAC:
        img_url = generate_seed_image(
            seed_img_dir,
            d_data["slug"],
            d_data["nombre"],
            f"{d_data['distrito']}, {d_data['provincia']}",
            d_data["categoria"],
        )
        destino = db.scalar(select(Destino).where(Destino.slug == d_data["slug"]))
        if destino is None:
            destino = Destino(
                **d_data,
                imagen_url=img_url,
                ultima_actualizacion=now,
                es_dato_de_prueba=True,
                publicado=True,
            )
            db.add(destino)
            db.flush()
        else:
            for key, value in d_data.items():
                setattr(destino, key, value)
            destino.imagen_url = img_url
            destino.es_dato_de_prueba = True
        destinos_by_slug[destino.slug] = destino

    servicios_creados_o_actualizados: list[Servicio] = []
    for idx, s_data in enumerate(SERVICIOS_DEMO, start=1):
        provider = providers_by_email[s_data["provider_email"]]
        destino = destinos_by_slug.get(s_data["destino_slug"])
        img_url = generate_seed_image(
            seed_img_dir,
            f"servicio-{idx}",
            s_data["nombre"],
            f"{s_data['categoria'].title()} · {s_data['distrito']}",
            s_data["categoria"],
        )
        servicio = db.scalar(
            select(Servicio).where(
                Servicio.prestador_id == provider.id,
                Servicio.nombre == s_data["nombre"],
            )
        )
        if servicio is None:
            servicio = Servicio(
                prestador_id=provider.id,
                destino_id=destino.id if destino else None,
                nombre=s_data["nombre"],
                categoria=s_data["categoria"],
                distrito=s_data["distrito"],
                descripcion=s_data["descripcion"],
                precio_referencial=s_data["precio_referencial"],
                unidad_precio=s_data["unidad_precio"],
                horario_referencial=s_data["horario_referencial"],
                disponibilidad_referencial=s_data["disponibilidad_referencial"],
                imagen_url=img_url,
                fuente=s_data["fuente"],
                ultima_actualizacion=now,
                es_dato_de_prueba=True,
                publicado=True,
                consentimiento_contacto_publico=True,
            )
            db.add(servicio)
            db.flush()
        else:
            servicio.destino_id = destino.id if destino else None
            servicio.imagen_url = img_url
            servicio.es_dato_de_prueba = True
            servicio.consentimiento_contacto_publico = True
        servicios_creados_o_actualizados.append(servicio)

    # Favorito inicial de ejemplo (idempotente)
    visitante = users_by_email["visitante@rutasvivas.pe"]
    ampay = destinos_by_slug["santuario-nacional-ampay"]
    fav_exists = db.scalar(
        select(Favorito).where(
            Favorito.usuario_id == visitante.id,
            Favorito.destino_id == ampay.id,
        )
    )
    if fav_exists is None:
        db.add(
            Favorito(
                usuario_id=visitante.id,
                tipo_item="destino",
                destino_id=ampay.id,
            )
        )

    # Opiniones de ejemplo (idempotentes)
    if servicios_creados_o_actualizados:
        primer_servicio = servicios_creados_o_actualizados[0]
        review_exists = db.scalar(
            select(Opinion).where(
                Opinion.usuario_id == visitante.id,
                Opinion.servicio_id == primer_servicio.id,
            )
        )
        if review_exists is None:
            db.add(
                Opinion(
                    usuario_id=visitante.id,
                    servicio_id=primer_servicio.id,
                    calificacion=5,
                    comentario="Excelente explicación sobre el bosque de intimpa y puntualidad en Tamburco.",
                )
            )

    db.commit()
    return {
        "usuarios": len(users_by_email),
        "prestadores": len(providers_by_email),
        "destinos": len(destinos_by_slug),
        "servicios": len(servicios_creados_o_actualizados),
    }


def main() -> None:
    with SessionLocal() as db:
        summary = seed_database(db)
        print(f"Seed completado con éxito: {summary}")


if __name__ == "__main__":
    main()
