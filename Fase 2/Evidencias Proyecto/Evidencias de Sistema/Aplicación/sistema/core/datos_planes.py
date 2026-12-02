"""Los tres planes de PreVet: precio, límites y lo que incluye cada uno.

Se usan en la página pública de planes y en la pantalla Suscripción de la clínica.
"""

# None = sin límite. El orden es el de las tarjetas en la página.
PLANES = {
    'basico': {
        'nombre': 'Básico',
        'precio': 34990,
        'para': 'Para clínicas que están comenzando',
        'funcionarios': 3,
        'duenos': 1000,
        'almacenamiento': '2 GB',
        'personalizacion': 'Marca PreVet',
        'incluye': ['Hasta 3 funcionarios', 'Hasta 1.000 dueños registrados',
                    '2 GB de almacenamiento', 'Marca PreVet'],
    },
    'profesional': {
        'nombre': 'Profesional',
        'precio': 49990,
        'para': 'Para clínicas en crecimiento',
        'funcionarios': 8,
        'duenos': 5000,
        'almacenamiento': '10 GB',
        'personalizacion': 'Logo de la veterinaria',
        'incluye': ['Hasta 8 funcionarios', 'Hasta 5.000 dueños registrados',
                    '10 GB de almacenamiento', 'Logo de la veterinaria'],
        'destacado': True,
    },
    'plus': {
        'nombre': 'Clínica Plus',
        'precio': 69990,
        'para': 'Para clínicas con alto volumen o sucursales',
        'funcionarios': 20,
        'duenos': None,
        'almacenamiento': '50 GB',
        'personalizacion': 'Logo y nombre de la veterinaria',
        'incluye': ['Hasta 20 funcionarios', 'Dueños registrados ilimitados',
                    '50 GB de almacenamiento', 'Logo y nombre de la veterinaria'],
    },
}

OPCIONES_PLAN = [(clave, datos['nombre']) for clave, datos in PLANES.items()]
