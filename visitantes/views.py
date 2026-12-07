from django.shortcuts import render, redirect, get_object_or_404
from django.core.paginator import Paginator
from .models import visitantes, Categoria, Imagen, Galeria, Perfil, Favorito
from .forms import VisitanteForm
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required, user_passes_test
import os
from django.conf import settings
from django.core.files.storage import FileSystemStorage
from django.db.models import Q
from django.http import JsonResponse

# ============ NUEVO - PUNTO 1 - DESCRIPCIONES LARGAS MANUALES ============
DESCRIPCIONES = {
    "Parroquia Religiosa Central": """Nombre: Parroquia de San José Villa de Allende.

Ubicación: San José Villa de Allende, Estado de México, C.P. 51000.

Coordenadas: aproximadamente 19.376° N, -100.155° O.

Puntos de referencia: Se encuentra en la zona centro de San José Villa de Allende, cerca de la plaza principal.

Días disponibles: Se puede visitar durante la semana; los horarios de celebraciones pueden variar.

Información del lugar: Es uno de los principales edificios religiosos del municipio y está dedicado a San José, santo patrono de la cabecera municipal. El municipio reconoce la parroquia como uno de sus sitios religiosos importantes.""",

    "Chalmita": """Ubicación: Comunidad de San Ildefonso, municipio de Villa de Allende, Estado de México, C.P. 51008.

Puntos de referencia: Se encuentra en la zona de San Ildefonso y es conocido como un espacio ecoturístico de la comunidad. Cuenta con áreas de albercas y un entorno natural.

Días disponibles para visita: No encontré un horario oficial publicado que confirme los días de apertura. Se recomienda consultar con los encargados antes de visitarlo.

Información del lugar: Es un espacio recreativo y ecoturístico de San Ildefonso, Villa de Allende, que cuenta con albercas de agua cristalina y áreas para disfrutar del descanso y la convivencia familiar. Está rodeado de un entorno natural y representa un atractivo turístico local para las personas de la comunidad y sus visitantes.""",
    
    "Santuario de la Mariposa Monarca": """Santuario de la Mariposa Monarca - Santa Teresa
Nombre: 🦋⛰️ Santuario de la Mariposa Monarca Cerro Pelón / Parador Turístico Santa Teresa - Macheros.

Ubicación: Comunidad de Santa Teresa, municipio de Villa de Allende / Donato Guerra, Estado de México, C.P. 51000. Sobre la zona limítrofe con Michoacán.

Coordenadas: aproximadamente 19.364° N, -100.289° O.

Puntos de referencia: Se encuentra dentro de la Reserva de la Biósfera Mariposa Monarca, en la parte alta de la Sierra de San Miguel (Cerro Pelón), a unos 15 km de la cabecera de Villa de Allende, acceso por la carretera Toluca-Zitácuaro.

Días disponibles: Temporada de avistamiento de noviembre a marzo, de lunes a domingo de 9:00 AM a 5:00 PM. Fuera de temporada permanece cerrado por conservación.

Información del lugar: Es parte de los santuarios del Estado de México que conforman la Reserva de la Biósfera Mariposa Monarca, declarada Patrimonio Natural de la Humanidad por la UNESCO desde 2008. Es uno de los sitios históricos donde se descubrió la hibernación de la monarca. El bosque es de oyamel y pino a más de 3,000 msnm. Cuenta con guías locales, renta de caballos y venta de alimentos. No se permite tocar mariposas, uso de flash o drones""",

    "Valle Escondido (Disney2)": """Nombre: Valle Escondido de la Hacienda.

Ubicación: Carretera Toluca-Zitácuaro Km. 56, Ampliación Los Berros, Villa de Allende, Estado de México, C.P. 51000.

Coordenadas: aproximadamente 19.390833° N, -100.085633° O.

Puntos de referencia: Se encuentra sobre la carretera federal Toluca-Zitácuaro, muy cerca de la cabecera municipal de Villa de Allende.

Días disponibles: De lunes a domingo de 10:30 AM a 4:30 PM.

Información del lugar: Es un centro turístico / atractivo natural del municipio de Villa de Allende. Está catalogado como Atracción Turística y cuenta con áreas verdes, zona para eventos y esparcimiento familiar. Es uno de los parajes recreativos más conocidos sobre la carretera Toluca-Zitácuaro y funciona como mirador y zona de descanso para visitantes que van hacia los santuarios de la mariposa monarca.""",

    "Parque Natural de Bosencheve": """Nombre: Parque Nacional Bosencheve.

Ubicación: Se encuentra en Villa de Allende y se extiende hacia Villa Victoria y Zitácuaro.

Gobierno de México

Coordenadas: aproximadamente 19.45° N, -100.18° O.

Puntos de referencia: Bosques, lagunas y arroyos de la zona de Bosencheve.

Días disponibles: Es un área natural; no tiene un horario turístico formal establecido, por lo que conviene acudir de día y consultar previamente las condiciones de acceso.

Información: Es un área natural protegida de aproximadamente 14,600 hectáreas, con bosques, lagunas y gran diversidad de flora y fauna. Se pueden realizar actividades de naturaleza como excursionismo, observación de fauna y campamento en las zonas permitidas.""",

    "La Peña": """Nombre: La Peña, San Ildefonso

Ubicación: Municipio de Villa de Allende, Estado de México, C.P. 51005.

Coordenadas: Para darte las coordenadas exactas de la peña que tú tienes en mente, necesitaría identificar el punto específico, porque “La Peña” también aparece como nombre de localidad y no quiero inventarte unas coordenadas.

Puntos de referencia: Se encuentra en la zona de San Ildefonso, conectada con San Felipe Santiago por caminos municipales.

Días disponibles para visita: Al ser un sitio natural/local, no encontré un horario oficial de apertura o cierre.

Información del lugar: Es una zona rural del municipio de Villa de Allende, caracterizada por su paisaje natural y formaciones rocosas. Puede utilizarse como ejemplo de atractivo natural de la región.""",

    "El Edén de la Joya": """Nombre: El Edén de La Joya.

Ubicación: Carretera Toluca-Zitácuaro, El Puerto Lengua de Vaca, municipio de Villa de Allende, Estado de México.

Coordenadas: 19.496868° N, -99.723251° O, de acuerdo con la ubicación compartida en Bing Maps.

Puntos de referencia: Se encuentra sobre la carretera Toluca-Zitácuaro, en la zona de El Puerto Lengua de Vaca, municipio de Villa de Allende.

Días disponibles para visita:
- Lunes: Cerrado.
- Martes: 10:00 a.m. – 7:00 p.m.
- Miércoles: 9:00 a.m. – 7:00 p.m.
- Jueves: 9:00 a.m. – 7:00 p.m.
- Viernes: 9:00 a.m. – 7:00 p.m.
- Sábado: 9:00 a.m. – 8:00 p.m.
- Domingo: 9:00 a.m. – 8:00 p.m.
Horario de visita: Abierto de martes a domingo. Los horarios varían según el día; los sábados y domingos cuenta con un horario más amplio. La información de horarios fue actualizada aproximadamente hace cinco años, por lo que se recomienda confirmarla antes de visitar el establecimiento.

Información del lugar: El Edén de La Joya es un establecimiento gastronómico ubicado en la carretera Toluca-Zitácuaro, en El Puerto Lengua de Vaca, Villa de Allende. Se especializa en la preparación de platillos de pescado, ofreciendo deliciosas opciones como trucha, bagre y mojarra preparada. Es un lugar donde los visitantes pueden disfrutar de la gastronomía y convivir con familiares y amigos en un ambiente agradable.""",

    "Sublime Valley Resort": """Nombre: Sublime Valley Resort.🛎️🍸

Ubicación: Camino a San Miguel, San José Villa de Allende, Estado de México, C.P. 51009.

Coordenadas: Se encuentra en la zona de San José Villa de Allende.

Puntos de referencia: Está rodeado de un entorno natural, cerca de la región de la Reserva de la Biosfera de la Mariposa Monarca.

Días disponibles para visita: No se encuentra disponible para hospedaje durante el periodo de cierre anunciado.
Cerrado temporalmente
Fechas de apertura y cierre:
- Fecha de cierre: 24 de noviembre de 2023.
- Fecha prevista de reapertura: 20 de febrero de 2027.
Estas fechas aparecen en las políticas de Expedia y Hotels.com; están sujetas a cambios.

Horario de servicio: Como referencia de sus políticas de hospedaje:
- Entrada (check-in): 12:00 a 20:00 horas.
- Salida (check-out): antes de las 12:00 horas.
- Alberca: 9:00 a 17:00 horas, según la información publicada.
Información del lugar: Sublime Valley Resort es un establecimiento turístico de hospedaje que ofrece habitaciones, restaurante, alberca, jardines y espacios para descansar. También está relacionado con Monarca Golf Course, un campo de golf de nueve hoyos. Se encuentra en una zona natural de Villa de Allende, ideal para el turismo de descanso y recreación.""",

    "Mirador de Santa Teresa": """🌄 Mirador de Santa Teresa 📍🌲 - Villa de Allende

Descripción:
El Mirador de Santa Teresa es un balcón natural ubicado en la comunidad de Santa Teresa. Desde aquí se puede observar la Presa Villa Victoria, el bosque de pinos y en días despejados el paisaje montañoso de la región. Es un sitio ideal para fotografía panorámica, descanso y apreciación del atardecer.

Ubicación:
Comunidad de Santa Teresa, Villa de Allende, Estado de México. Cerca de la Iglesia de Santa Teresa.

Coordenadas:
19.383218, -100.183942

Horario:
Espacio natural abierto. Se recomienda visitar de 07:00 a 19:00 horas.

Costo:
Entrada libre.

Qué llevar:
Suéter, calzado cómodo, agua y celular con batería para fotografías. Se pide no dejar basura y respetar el entorno.

Recomendación:
Llegar alrededor de las 18:00 horas para disfrutar del atardecer y obtener las mejores fotografías para tu página.""",

    "La Charca": """La Charca Villa de Allende Estado de México

Descripción: La Charca es un pequeño humedal y cuerpo de agua natural ubicado en la comunidad de San Pablo Malacatepec en el municipio de Villa de Allende. Es un paraje tranquilo rodeado de bosque y pastizales ideal para el descanso, la observación de aves y la fotografía de paisaje.

Ubicación: MZ 008 Villa de Allende Estado de México

Coordenadas: 19.371836, -100.143018

Horario: Espacio natural abierto, se recomienda visitar de 08:00 a 18:00 horas

Servicios: Entrada libre, sin servicios comerciales

Cómo llegar: Desde San José Villa de Allende tomar carretera hacia San Pablo Malacatepec a pocos minutos del centro de la comunidad""",

    "Tamales de Olla": """- Ingredientes:
    Masa de maíz
    manteca de cerdo o vegetal
    azúcar
    colorante rosa comestible
    canela
    pasitas
    hojas de maíz secas para envolver.

- Proceso de elaboración:
Se bate la manteca con el azúcar hasta que quede esponjosa.
Se agrega la masa, la canela y el color rosa y se amasa bien.
Se remojan las hojas de maíz.
Se pone una porción de masa en cada hoja, se le ponen pasitas, se dobla la hoja y se acomodan parados en una vaporera.
Se cuecen al vapor como 1 hora hasta que la masa se despega de la hoja.

- Significado: El tamal es una comida ancestral, se hacía desde antes de la llegada de los españoles. El color rosa los hace festivos y dulces, son los de los niños y de las mañanas de fiesta. Representan la unión familiar, porque se hacen entre varias personas en las "tamaladas". Se comen mucho el Día de la Candelaria.""",

    "Pulque Artesanal": """PULQUE

- Ingredientes:
Aguamiel, que es la savia que sale del maguey pulquero.
A veces se le agrega fruta, como piña, guayaba, fresa, apio o nuez, para hacerlo curado.
No lleva alcohol agregado, el alcohol sale solo de la fermentación.

- Proceso de elaboración:
Se espera a que el maguey madure, entre 8 y 12 años.
Se le corta el centro, que es el corazón, y se raspa para que empiece a soltar aguamiel.
El tlachiquero va todos los días, en la mañana y en la tarde, a raspar el maguey y a sacar el aguamiel con un acocote.
Ese aguamiel se lleva al tinacal, se cuela y se le pone un poco de pulque ya fermentado, que es la semilla, para que fermente.
En 1 o 2 días ya está listo el pulque natural, blanco y espumoso.
Si se quiere curado, se licúa con la fruta.

- Significado: El pulque es una bebida ancestral, de antes de que llegaran los españoles. Para los pueblos como el mazahua, el otomí y el nahua era una bebida sagrada, que se usaba en fiestas, en rituales y para ofrecer a los dioses. También era medicina y alimento, porque decían que daba fuerza y curaba. Hoy es símbolo de identidad mexicana y de los pueblos originarios, y aunque por mucho tiempo lo hicieron menos, ahora volvió a estar de moda en las pulquerías. Representa el trabajo del campo, el respeto al maguey y la tradición que se pasa de padres a hijos.""",

    "Tortillas hechas a mano": """- Ingredientes:
    Maíz nixtamalizado
    agua
    sal.

- Proceso de elaboración:
Se cuece el maíz con agua y cal para hacer el nixtamal.
Se muele para obtener masa.
Se hacen bolitas, se aplastan con tortilladora o a mano hasta que quedan redondas y delgadas.
Se cuecen en comal caliente, se voltean de los dos lados hasta que se inflan un poquito y se guardan en servilleta para que no se enfríen.

- Significado: Es la base de toda la comida mexicana. Para los pueblos antiguos el maíz era sagrado, era como un dios que les daba vida. Sin tortilla no hay taco, ni quesadilla, ni enchilada. Representa la identidad de México, está en todas las mesas, ricas o pobres.""",

    "Dulce de Calabaza": """- Ingredientes:
    Calabaza de Castilla en trozos
    piloncillo
    canela en rama
    clavo de olor y agua.

- Proceso de elaboración: Se lava y se parte la calabaza en trozos grandes.
En una olla se pone agua con piloncillo y canela hasta que se hace una miel.
Se acomoda la calabaza con la cáscara hacia abajo, se tapa y se cuece a fuego lento por 1 hora hasta que la calabaza queda suave y brillosa por la miel.

- Significado: Es el dulce de Día de Muertos. Se pone en las ofrendas para los difuntos porque es dulce, huele a canela y es de temporada. El nombre "en tacha" viene de las ollas grandes llamadas tachos donde se hacía. Representa la tradición, el recuerdo de los que ya no están y la cosecha de otoño.""",

    "Pinole": """- Ingredientes:
    Maíz tostado
    canela en polvo
    azúcar o piloncillo
    A veces cacao

- Proceso de elaboración:
Se tuesta el maíz en comal hasta que queda dorado y huele rico.
Se muele en metate o molino hasta que quede un polvo fino.
Se mezcla con canela y azúcar.
Se puede comer a cucharadas, con agua o con leche caliente como bebida.

- Significado: Era el alimento de los viajeros, campesinos y corredores, porque daba mucha energía y aguantaba muchos días sin echarse a perder. Representa la sabiduría de los abuelos: con puro maíz podían sobrevivir y trabajar todo el día. Hoy se considera un superalimento natural.""",

    "Mole Rojo Artesanal": """- Ingredientes: Pollo,
    chiles secos (ancho, mulato y pasilla),
    chocolate,
    ajonjolí,
    cacahuate,
    almendra,
    plátano,
    tortilla,
    canela,
    cebolla,
    ajo,
    caldo de pollo y sal.
    Para el arroz:
    arroz,
    jitomate,
    cebolla,
    ajo,
    chícharos y caldo.
- Proceso de elaboración:
Se cuece el pollo.
Se tuestan y se fríen los chiles, semillas, especias y tortilla.
Todo se muele con caldo hasta que queda una salsa espesa.
Se hierve la salsa a fuego lento, se le agrega chocolate y se mete el pollo para que se bañe.
Aparte se fríe el arroz, se le agrega jitomate licuado y chícharos y se cuece.
Al final se sirve el pollo con mucho mole y ajonjolí encima.

- Significado: Es el platillo de fiesta y orgullo de Puebla. Representa la mezcla de México y España, porque junta el chile y el maíz con el chocolate y las especias que llegaron de Europa. Se hace para bodas, 15 años y fiestas grandes, es símbolo de que algo es importante.""",

    "Tacos de Barbacoa": """- Ingredientes:
    Tortillas de maíz,
    carne de suadero o de res,
    cebolla picada,
    cilantro fresco,
    limones,
    salsa roja o verde,
    sal y un poco de aceite o manteca para dorar la carne.

- Proceso de elaboración:
Se cuece la carne en agua con sal, cebolla y ajo hasta que quede bien suave y se pueda deshebrar.
Se deshebra y se dora un poco en el comal con su propio jugo para que agarre sabor.
Se calientan las tortillas, se les pone la carne, se les agrega cebolla, cilantro y salsa al gusto.
Se sirven calientes con limón al lado.

- Significado: Es el taco callejero por excelencia, el de la taquería de la esquina. Representa la cultura de comer de pie, rápido y en compañía, algo muy mexicano. El taco es símbolo de identidad de México en todo el mundo, porque con algo tan sencillo como una tortilla, carne y salsa se crea un platillo que une a todos, sin importar la clase social.""",

    "Tortitas de Flor de Calabaza": """- Ingredientes:
    Flor de zompantle (colorín) limpia y cocida,
    huevos,
    queso fresco o panela desmoronado,
    harina o pan molido,
    sal,
    aceite para freír.
    Para el caldillo:
    jitomate,
    cebolla,
    ajo,
    chile serrano y epazote.

- Proceso de elaboración: Se limpia la flor, se le quitan los pistilos y se cuece unos minutos en agua con sal. Se escurre muy bien. Se baten las claras a punto de turrón, se agregan las yemas, la flor y el queso. Se forman las tortitas con una cuchara y se fríen en aceite caliente hasta que queden doradas por los dos lados. Aparte se hace el caldillo licuando jitomate, cebolla, ajo y chile, se fríe con epazote y ahí se meten las tortitas a que hiervan un ratito.

- Significado: Es un platillo muy mazahua y muy de Cuaresma y Semana Santa, porque no lleva carne. La flor de zompantle es de temporada y viene de los árboles que hay en los pueblos del Estado de México. Representa la tradición de cocinar en familia.""",

    "Charales con Nopales en Salsa Verde": """- Ingredientes:
    Papas,
    nopales limpios y picados,
    charales secos,
    tomates verdes,
    chile serrano,
    cebolla,
    ajo,
    cilantro,
    epazote,
    sal,
    aceite y tortillas de maíz para acompañar.

- Proceso de elaboración: Se cuecen las papas en agua con sal hasta que queden suaves y se parten en cuadritos. Se cuecen los nopales aparte para quitarles la baba y se escurren. Se hace la salsa verde licuando tomate verde cocido con chile serrano, cebolla, ajo y cilantro. Se fríe la salsa en un poco de aceite, se le agregan las papas y los nopales, se le ponen los charales ya limpios y se deja hervir con epazote hasta que todo agarre sabor. Se sirve caliente con tortillas.

- Significado: Es un platillo muy mazahua y muy del Estado de México, de los que se hacen con lo que da la milpa y el lago. Las papas y los nopales son de la tierra y los charales son de los lagos y presas de la región.""",

    "Tamales de Hoja de Platano": """TAMALES DE HOJA DE PLÁTANO

- Ingredientes:
Masa de maíz,
manteca,
caldo de pollo o cerdo,
pollo o cerdo deshebrado,
salsa roja o verde,
chiles,
ajo,
cebolla,
sal y hojas de plátano asadas para envolver.

- Proceso de elaboración:
Se bate la manteca con la masa y el caldo hasta que quede suave.
Se asa la hoja de plátano para que no se rompa.
Se pone una porción de masa, en el centro la carne con salsa, se dobla la hoja como paquetito y se amarra.
Se acomodan en vaporera y se cuecen al vapor por 1 hora y media hasta que la masa se despega de la hoja.

- Significado: Es un tamal de fiesta, típico de Oaxaca, Veracruz y el sur de México. La hoja de plátano le da un sabor ahumado y lo hace más especial que el tamal de hoja de maíz. Se hace para celebraciones, reuniones familiares y Día de Muertos. Representa la tradición de cocinar en familia y el maíz como alimento sagrado.""",

    "Bolso Artesanal": """BOLSA / MORRAL AZUL

- Descripción: Bolsa cruzada con estrellas de 8 picos en azul marino y azul claro, asa trenzada

- Materiales: Tela de algodón, hilo acrilán, bordado a mano en punto de cruz

- Significado: La estrella es el cosmos, la guía y la protección

- Género: Mujer, pero hoy es unisex""",

    "Camisa de Nahua": """BLUSA MAZAHUA MORADA

- Descripción: Blusa morada manga larga, cuello alto, encaje blanco y pecho bordado con listones dorados

- Materiales: Satín o algodón, encaje, listón, hilo de seda, bordado a mano

- Significado: El bordado en el pecho es el corazón y la feminidad, se usa en fiestas

- Género: Mujer""",

    "Rebozo Artesanal": """REBOZO

- Descripción: Prenda que cubre hombros y cabeza, tejido en rojo y blanco

- Materiales: Lana, algodón, telar de cintura, tintes naturales

- Significado: Protección, respeto y pudor, también sirve para cargar bebés

- Género: Mujer""",

    "Centro de Mesa": """- Descripción: Paño blanco con 3 flores grandes rojas y orilla de flores chiquitas

- Materiales: Manta o algodón, hilo de algodón de colores, bordado a mano

- Significado: Las flores son fertilidad, tierra, vida y alegría

- Género: No es ropa, es para el hogar""",

    "Mantel Mazahua": """- Descripción: Paño cuadrado blanco con venados café y negro, flores y grecas

- Materiales: Manta de algodón, hilo de algodón y lana, bordado a mano

- Significado: El venado es el animal sagrado protector, las grecas son el camino de la vida

- Género: No es ropa, es para el hogar""",

    "Faja Artesanal": """- Descripción: Cinta larga en rojo y rosa con venados y flores, con flecos trenzados

- Materiales: Lana, hilo de algodón, hilo acrilán, telar de cintura

- Significado: El venado es fuerza y conexión con el monte, el rojo es la vida

- Género: Mujer, para sujetar el enredo o falda""",

    "Tiras de Tela con Bordados Mazahuas": """Tiras de tela con bordados mazahuas

Materiales: Tela, hilos de algodón de diferentes colores, agujas y tijeras.

Descripción: Son tiras de tela decoradas con bordados de flores, figuras geométricas y grecas de distintos colores.

Significado: Representan la identidad mazahua, la creatividad y la conservación de sus diseños tradicionales.

Género: Unisex (Principalmente mujer).""",

    "Bordado en Tela a mano": """Materiales: Tela blanca, hilos de colores, agujas, tijeras y bastidor.

Descripción: Es un bordado sobre tela blanca que muestra dos animales parecidos a venados, acompañados de flores y figuras decorativas.

Significado: Los animales y las flores representan la naturaleza y la relación de las comunidades con su entorno.

Género: Hombre y mujer, porque puede utilizarse para decorar prendas y accesorios de ambos.""",

    "Muñecos de trapo": """Muñecos mazahuas

Descripción: Son muñecos artesanales que representan a una familia mazahua. El hombre lleva sombrero y vestimenta bordada, mientras que la mujer utiliza falda, blusa y rebozo.

Significado: Representan las costumbres, la vida familiar y la vestimenta tradicional del pueblo mazahua.

Género:
Muñeco grande: hombre.
Muñeca grande: mujer.
Muñeca pequeña: mujer.""",

    "Carteras de Tela Bordadas": """Carteras de tela bordadas

Materiales: Tela, hilos de colores, agujas, cierre, forro y tijeras.

Descripción: Son carteras elaboradas con tela y decoradas con bordados de flores y figuras en colores llamativos. Sirven para guardar dinero y objetos pequeños.

Significado: Representan el trabajo artesanal, la creatividad y la conservación de los bordados tradicionales.

Género: Hombre y mujer.""",

    "Feria de la Barbacoa": """LA FERIA DE LA BARBACOA EN SAN JOSÉ VILLA DE ALLENDE, ESTADO DE MÉXICO

1. Datos generales del municipio

Villa de Allende es uno de los 125 municipios del Estado de México y su cabecera municipal es la población de San José Villa de Allende. 4402

Se ubica al oeste del estado y limita al norte con San José del Rincón, al sureste con Amanalco, al sur y suroeste con Donato Guerra, al este con Villa Victoria y al oeste con Zitácuaro, Michoacán. 4402

Su nombre actual es en honor a Ignacio Allende, héroe de la Independencia de México, pero antes se llamó Malacatepec. Sus primeros pobladores fueron indígenas mazahuas, por eso hasta hoy la cultura mazahua es muy importante en el municipio.

2. ¿Qué es la barbacoa y por qué es tan importante ahí?

La barbacoa de borrego se ha convertido en toda una tradición para Villa de Allende, por lo que se ha convertido en un municipio referente en la elaboración de este platillo en el sur mexiquense. 4402

La barbacoa tradicional se prepara con carne de borrego cocida lentamente en horno de tierra, envuelta en pencas de maguey, con brasas y piedras calientes. Se sirve en tacos con tortillas hechas a mano, salsa, cebolla, cilantro y consomé. No es solo comida, es una forma de convivir en familia, en fiestas y en fines de semana.

Domingo 22 de noviembre de 2026:
- Tradicional Concurso de Barbacoa a las 11:00 AM, donde se califica el sabor y la presentación. El primer lugar gana $8,000 pesos
- Rodada de Autos Clásicos, con registro a las 8:00 AM en Bosencheve y salida a las 9:00 AM rumbo al recinto ferial.""",

    "Dia de Muertos": """El Día de Muertos es una de las tradiciones más emblemáticas de México, declarada Patrimonio Cultural Inmaterial de la Humanidad por la UNESCO. Se celebra principalmente el 1 y 2 de noviembre (con los primeros preparativos y la llegada de ánimas desde finales de octubre).

Fechas y significado de la llegada

* 28 de octubre: Dedicado a personas que fallecieron de forma trágica o en accidentes.
* 31 de octubre: Honra a los niños que murieron sin ser bautizados o "angelitos".
* 1 de noviembre (Día de Todos los Santos): Se recuerda a los niños y menores de edad.
* 2 de noviembre (Día de los Fieles Difuntos): Se conmemora a los adultos fallecidos.

Elementos principales de la ofrenda (Altar)

* Flor de Cempasúchil: Sus pétalos y aroma guían a las almas hacia el altar.
* Veladoras y Copal/Incienso: La luz y el humo purifican el ambiente e iluminan el camino.
* Pan de Muerto: Representa el ciclo de la vida y la muerte, con formas que aluden a los huesos y lágrimas.
* Agua y Sal: El agua mitiga la sed del ánima tras su largo viaje; la sal sirve para la purificación.
* Fotografías y objetos personales: Para honrar y recordar a la persona o mascota fallecida.
* Calaveritas de azúcar o chocolate: Hacen referencia a la presencia de la muerte con un sentido festivo.""",

    "Navidad": """"""
}

# ============ TU CODIGO QUE YA TENIAS - YA CORREGIDO ============

def login_view(request):
    error = None
    if request.method == 'POST':
        usuario = request.POST.get('usuario')
        password = request.POST.get('pass')
        user = authenticate(request, username=usuario, password=password)
        if user:
            login(request, user)
            if user.is_superuser or user.is_staff or user.username == 'admin':
                return redirect('panel_admin')
            return redirect('inicio')
        else:
            error = "Usuario o contraseña incorrectos"
    return render(request, 'visitantes/login.html', {'error': error})

def registro(request):
    error = None
    if request.method == 'POST':
        nombre = request.POST.get('nombre')
        usuario = request.POST.get('usuario')
        correo = request.POST.get('correo')
        password = request.POST.get('pass')
        if User.objects.filter(username=usuario).exists():
            error = "Ese usuario ya existe, elige otro"
        else:
            user = User.objects.create_user(username=usuario, email=correo, password=password, first_name=nombre)
            Perfil.objects.get_or_create(user=user)
            login(request, user)
            return redirect('bienvenida')
    return render(request, 'visitantes/registro.html', {'error': error})

def bienvenida(request):
    mostrar = request.user.is_authenticated
    return render(request, 'visitantes/bienvenida.html', {'mostrar_popup': mostrar})

def inicio(request):
    if request.method == 'POST':
        formulario = VisitanteForm(request.POST)
        if formulario.is_valid():
            formulario.save()
            return redirect('inicio')
    else:
        formulario = VisitanteForm()
    visitantes_lista = visitantes.objects.all().order_by('-fecha_registro')
    return render(request, 'visitantes/inicio.html', {'formulario': formulario, 'visitantes': visitantes_lista, 'categorias': Categoria.objects.all()})

def ayuda(request):
    return render(request, 'visitantes/ayuda.html')

def acerca(request):
    return render(request, 'visitantes/acerca.html')

def multimedia(request):
    return render(request, 'visitantes/multimedia.html')

def es_admin(user):
    return user.is_superuser or user.is_staff or user.username == 'admin'

@login_required(login_url='login')
@user_passes_test(es_admin, login_url='inicio')
def panel_admin(request):
    return render(request, 'visitantes/admin.html', {
        'usuarios': User.objects.filter(is_superuser=False).order_by('-date_joined'),
        'categorias': Categoria.objects.all(),
        'imagenes': Imagen.objects.all().order_by('id'),
        'galerias': Galeria.objects.all().order_by('id'),
    })

@login_required(login_url='login')
@user_passes_test(es_admin, login_url='inicio')
def eliminar_usuario(request, id):
    if request.method == 'POST':
        u = get_object_or_404(User, id=id)
        u.delete()
    return redirect('panel_admin')

@login_required(login_url='login')
@user_passes_test(es_admin, login_url='inicio')
def editar_usuario(request, id):
    usuario = get_object_or_404(User, id=id)
    if request.method == 'POST':
        usuario.first_name = request.POST.get('first_name')
        usuario.username = request.POST.get('username')
        usuario.email = request.POST.get('email')
        password = request.POST.get('password')
        if password:
            usuario.set_password(password)
        usuario.save()
        return redirect('panel_admin')
    return render(request, 'visitantes/editar_usuario.html', {'usuario': usuario})

@login_required(login_url='login')
@user_passes_test(es_admin, login_url='inicio')
def agregar_categoria(request):
    if request.method == 'POST':
        nombre = request.POST.get('nombre')
        nombre_imagen = request.POST.get('nombre_imagen')
        if nombre:
            Categoria.objects.create(nombre=nombre, nombre_imagen=nombre_imagen or 'img3.jpeg')
    return redirect('panel_admin')

@login_required(login_url='login')
@user_passes_test(es_admin, login_url='inicio')
def eliminar_categoria(request, id):
    if request.method == 'POST':
        c = get_object_or_404(Categoria, id=id)
        c.delete()
    return redirect('panel_admin')

@login_required(login_url='login')
@user_passes_test(es_admin, login_url='inicio')
def agregar_imagen(request):
    if request.method == 'POST':
        titulo = request.POST.get('titulo')
        descripcion = request.POST.get('descripcion')
        nombre_imagen = request.POST.get('nombre_imagen')
        categoria_id = request.POST.get('categoria')
        link_maps = request.POST.get('link_maps')
        if titulo and categoria_id:
            categoria = get_object_or_404(Categoria, id=categoria_id)
            Imagen.objects.create(
                titulo=titulo,
                descripcion=descripcion,
                nombre_imagen=nombre_imagen or 'img1.jpeg',
                categoria=categoria,
                link_maps=link_maps
            )
    return redirect('panel_admin')

@login_required(login_url='login')
@user_passes_test(es_admin, login_url='inicio')
def eliminar_imagen(request, id):
    if request.method == 'POST':
        img = get_object_or_404(Imagen, id=id)
        img.delete()
    return redirect('panel_admin')

@login_required(login_url='login')
@user_passes_test(es_admin, login_url='inicio')
def editar_imagen(request, id):
    img = get_object_or_404(Imagen, id=id)
    if request.method == 'POST':
        img.categoria_id = request.POST.get('categoria')
        img.titulo = request.POST.get('titulo')
        img.descripcion = request.POST.get('descripcion')
        img.nombre_imagen = request.POST.get('nombre_imagen')
        img.link_maps = request.POST.get('link_maps')
        img.save()
        return redirect('panel_admin')
    categorias = Categoria.objects.all()
    return render(request, 'visitantes/editar_imagen.html', {'img': img, 'categorias': categorias})

def _guardar_en_static_sin_duplicar(archivo):
    carpeta_static = os.path.join(settings.BASE_DIR, 'visitantes', 'static', 'visitantes', 'img')
    os.makedirs(carpeta_static, exist_ok=True)
    storage = FileSystemStorage(location=carpeta_static)
    nombre_archivo = archivo.name
    if storage.exists(nombre_archivo):
        return nombre_archivo
    storage.save(nombre_archivo, archivo)
    return nombre_archivo

@login_required(login_url='login')
@user_passes_test(es_admin, login_url='inicio')
def agregar_galeria(request):
    if request.method == 'POST':
        nombre = (request.POST.get('nombre') or '').strip()
        categoria_id = request.POST.get('categoria')
        imagen_id = request.POST.get('imagen_principal')
        archivos = request.FILES.getlist('imagenes_galeria')
        if categoria_id and imagen_id and archivos:
            categoria = get_object_or_404(Categoria, id=categoria_id)
            imagen_principal = get_object_or_404(Imagen, id=imagen_id)
            nombres = [n.strip() for n in nombre.split(',') if n.strip()] if nombre else []
            for i, archivo in enumerate(archivos, start=1):
                nombre_archivo_guardado = _guardar_en_static_sin_duplicar(archivo)
                if Galeria.objects.filter(imagen_principal=imagen_principal, nombre_imagen=nombre_archivo_guardado).exists():
                    continue
                if len(nombres) > 1:
                    nombre_final = nombres[i-1] if i <= len(nombres) else nombre_archivo_guardado
                elif len(nombres) == 1:
                    nombre_final = nombres[0] if len(archivos) == 1 else f"{nombres[0]} {i}"
                else:
                    nombre_final = nombre_archivo_guardado
                Galeria.objects.create(
                    nombre=nombre_final,
                    categoria=categoria,
                    imagen_principal=imagen_principal,
                    imagen=None,
                    nombre_imagen=nombre_archivo_guardado
                )
    return redirect('panel_admin')

@login_required(login_url='login')
@user_passes_test(es_admin, login_url='inicio')
def eliminar_galeria(request, id):
    if request.method == 'POST':
        g = get_object_or_404(Galeria, id=id)
        g.delete()
    return redirect('panel_admin')

@login_required(login_url='login')
@user_passes_test(es_admin, login_url='inicio')
def editar_galeria(request, id):
    foto = get_object_or_404(Galeria, id=id)
    if request.method == 'POST':
        foto.nombre = request.POST.get('nombre') or foto.nombre
        foto.categoria_id = request.POST.get('categoria')
        foto.imagen_principal_id = request.POST.get('imagen_principal')
        if request.FILES.get('imagen'):
            nombre_nuevo = _guardar_en_static_sin_duplicar(request.FILES.get('imagen'))
            foto.imagen = None
            foto.nombre_imagen = nombre_nuevo
        elif request.POST.get('nombre_imagen'):
            foto.nombre_imagen = request.POST.get('nombre_imagen').strip()
            foto.imagen = None
        foto.save()
        return redirect('panel_admin')
    return render(request, 'visitantes/editar_galeria.html', {
        'foto': foto,
        'categorias': Categoria.objects.all(),
        'imagenes': Imagen.objects.all().order_by('id'),
    })

def artesanias_view(request):
    return render(request, 'visitantes/artesanias.html')

def artesanias2_view(request):
    return render(request, 'visitantes/artesanias2.html')

def ayuda_view(request):
    return render(request, 'visitantes/ayuda.html')

def gastronomia_view(request):
    return render(request, 'visitantes/gastronomia.html')

def gastronomia2_view(request):
    return render(request, 'visitantes/gastronomia2.html')

def lugares_view(request):
    return render(request, 'visitantes/lugares.html')

def lugares2_view(request):
    return render(request, 'visitantes/lugares2.html')

def multimedia_view(request):
    return render(request, 'visitantes/multimedia.html')

def categoria_detalle(request, id):
    categoria = get_object_or_404(Categoria, id=id)
    lista = Imagen.objects.filter(categoria=categoria).order_by('id')
    q = request.GET.get('q', '').strip()
    if q:
        lista = lista.filter(
            Q(titulo__icontains=q) |
            Q(descripcion__icontains=q)
        )
    paginator = Paginator(lista, 3)
    page_number = request.GET.get('page')
    imagenes = paginator.get_page(page_number)
    return render(request, 'visitantes/categoria_detalle.html', {
        'categoria': categoria,
        'imagenes': imagenes,
        'q': q,
    })

def lugar_detalle(request, id):
    lugar = get_object_or_404(Imagen, id=id)
    info_manual = DESCRIPCIONES.get(lugar.titulo, lugar.descripcion)
    # NUEVO - FAVORITOS ❤️
    es_favorito = False
    if request.user.is_authenticated:
        es_favorito = Favorito.objects.filter(user=request.user, imagen=lugar).exists()
    return render(request, 'visitantes/lugar_detalle.html', {
        'lugar': lugar,
        'categoria': lugar.categoria,
        'info_manual': info_manual,
        'galeria': lugar.galeria.all(),
        'es_favorito': es_favorito,
    })

def galeria_view(request, id):
    lugar = get_object_or_404(Imagen, id=id)
    fotos = lugar.galeria.all().order_by('id')
    return render(request, 'visitantes/galeria.html', {
        'lugar': lugar,
        'imagen': lugar,
        'categoria': lugar.categoria,
        'fotos': fotos,
        'galerias': fotos,
    })

def logout_view(request):
    logout(request)
    return redirect('login')

def sugerencias_lugares(request, id):
    q = request.GET.get('q', '').strip()
    if not q:
        return JsonResponse({'resultados': []})
    categoria = get_object_or_404(Categoria, id=id)
    resultados = Imagen.objects.filter(categoria=categoria).filter(
        Q(titulo__icontains=q) | Q(descripcion__icontains=q)
    ).order_by('id')[:5]
    datos = []
    for img in resultados:
        datos.append({
            'id': img.id,
            'titulo': img.titulo,
            'imagen': img.nombre_imagen,
        })
    return JsonResponse({'resultados': datos})

# ============ PERFIL - SOLO LECTURA ============
@login_required(login_url='login')
def perfil(request):
    user = request.user
    mi_perfil, _ = Perfil.objects.get_or_create(user=user)
    foto_url = None
    if mi_perfil.foto:
        try:
            foto_url = mi_perfil.foto.url
        except Exception:
            foto_url = None
    # NUEVO - FAVORITOS ❤️
    favoritos = Favorito.objects.filter(user=user).select_related('imagen', 'imagen__categoria').order_by('-fecha')
    return render(request, 'visitantes/perfil.html', {
        'foto_url': foto_url,
        'favoritos': favoritos,
    })

# ============ EDITAR PERFIL - PAGINA APARTE CON BOTON EN EL CENTRO ============
@login_required(login_url='login')
def editar_perfil(request):
    user = request.user
    mi_perfil, _ = Perfil.objects.get_or_create(user=user)

    if request.method == 'POST':
        user.first_name = request.POST.get('first_name', user.first_name)
        user.last_name = request.POST.get('last_name', user.last_name)
        user.email = request.POST.get('email', user.email)

        nuevo_usuario = request.POST.get('username', user.username)
        if nuevo_usuario != user.username and User.objects.filter(username=nuevo_usuario).exclude(id=user.id).exists():
            return render(request, 'visitantes/editar_perfil.html', {'error': 'Ese usuario ya existe, elige otro'})

        user.username = nuevo_usuario

        password = request.POST.get('password')
        if password:
            user.set_password(password)

        user.save()

        if request.FILES.get('foto'):
            mi_perfil.foto = request.FILES.get('foto')
            mi_perfil.save()

        if password:
            from django.contrib.auth import update_session_auth_hash
            update_session_auth_hash(request, user)

        return redirect('perfil')

    return render(request, 'visitantes/editar_perfil.html')

# ============ FAVORITOS ❤️ - DAR / QUITAR ============
@login_required(login_url='login')
def toggle_favorito(request, id):
    lugar = get_object_or_404(Imagen, id=id)
    fav = Favorito.objects.filter(user=request.user, imagen=lugar).first()
    if fav:
        fav.delete()
    else:
        Favorito.objects.create(user=request.user, imagen=lugar)
    return redirect('lugar_detalle', id=lugar.id)