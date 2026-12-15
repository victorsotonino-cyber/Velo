# GRIM MARKET Discord Bot — Python

GRIM MARKET es un bot multipropósito para Discord construido con Python y discord.py. Está organizado por módulos, admite comandos slash y de prefijo, y guarda configuración y registros separados por servidor. Las funciones toman como referencia patrones habituales de aplicaciones de soporte, moderación y comunidad del directorio de Discord; no copia el código privado de otras aplicaciones.

## Requisitos

- Python 3.12 recomendado.
- Una aplicación y un bot creados en Discord Developer Portal.
- El token del bot guardado como variable de entorno DISCORD_TOKEN.
- El ID del servidor guardado como GUILD_ID para registrar los comandos de esa comunidad.
- Activar Server Members Intent y Message Content Intent en el Developer Portal.

## Ejecutar localmente

1. Crea un entorno virtual: python -m venv .venv.
2. Actívalo e instala dependencias: python -m pip install -r requirements.txt.
3. Copia .env.example a .env y rellena DISCORD_TOKEN y GUILD_ID.
4. Inicia el bot: python main.py.
5. Ejecuta pruebas: python -m unittest discover -s tests -v.

No subas .env a GitHub, no insertes tokens en archivos y no compartas el token por chat. Si un token es inválido, vuelve a generarlo en Discord Developer Portal y actualízalo de forma privada en el hosting.

## Comandos

Los comandos híbridos funcionan como comandos slash y con el prefijo configurado, que por defecto es !.

- General: /help, /ping, /serverinfo, /userinfo.
- Verificación: /verify setup (configura el rol y publica el panel), /verify panel, /verify status y /verify off. Los miembros pulsan el botón para recibir el rol verificado; el panel es persistente tras reinicios. También funciona con !verify o !verificacion.\n- Moderación: /ban, /unban, /kick, /timeout, /untimeout, /warn, /warnings, /clear, /purge-user, /slowmode, /lock, /unlock y /nick. Las acciones principales también se registran en el canal configurado con /botconfig logs.
- Roles: /role add y /role remove; se bloquean roles con permisos sensibles y se comprueba la jerarquía.
- Tickets: /ticket setup (panel público con selector, ayuda y Mis tickets), /ticket route, /ticket max-open, /ticket close, /ticket claim, /ticket unclaim, /ticket reopen, /ticket control lock/unlock/pin/autoclose/autoclose-off/canned-list/canned-add/canned-remove/canned-use, /ticket add, /ticket remove, /ticket rename, /ticket transfer, /ticket priority, /ticket move, /ticket note add/list, /ticket blacklist-add/remove, /ticket list, /ticket stats, /ticket transcript, /ticket delete, /ticket timer, /ticket stoptimer, /ticket client y /ticket remember.
- Panel visual público de tienda: /shop panel (selector de producto, catálogo destacado, Mi carrito, Mis pedidos y Actualizar; se restaura tras reinicios cuando se conserva el almacenamiento de datos).
- Catálogo: /shop list, /shop browse (menú interactivo efímero), /shop add, /shop edit, /shop image, /shop stock y /shop remove.
- Carrito: /shop cart-add, /shop cart-remove, /shop cart-view, /shop cart-clear y /shop checkout (varios productos por checkout).
- Pedidos: /shop order, /shop my-orders, /shop orders, /shop cancel, /shop order-status y /shop order-expiry.
- Informes: /shop stats y /shop low-stock.
- Métodos de pago informativos: /shop payment add y /shop payment remove.
- Reseñas y vouches: /shop review (solo pedidos completados del propio cliente), /shop reviews, /vouch (requiere cliente, producto e importe) y /vouches. Cada vouch suma su importe a una meta inicial de $100 y muestra el progreso acumulado; también funciona con el prefijo, por ejemplo: `!vouch @cliente "Producto" 8 detalles de la venta`.
- Reputación de la tienda: /legit publica un panel «¿ES GRIM MARKET LEGIT?» con botones Sí/No, contador de confirmaciones positivas y votos editables; el registro se guarda por servidor y se restaura tras reinicios.
- Comunidad: /suggestion, /poll, /afk, /remind, /reminders, /reminder-cancel, /rank y /leaderboard.
- Sorteos gratuitos: /giveaway start, /giveaway end y /giveaway reroll.
- Comunicación: /say y /announce.
- Panel interactivo de administración: /botconfig panel (canales de bienvenida/logs, rol de autorol y botones para alternar bienvenida, autorol y AutoMod).
- Configuración por comandos: /botconfig show, /botconfig welcome, /botconfig welcome-off, /botconfig logs, /botconfig autorole, /botconfig autorole-off, /botconfig automod, /botconfig blockword-add y /botconfig blockword-remove.

Ejemplos con prefijo: !ping, !ticket claim, !shop list y !shop my-orders.

## Paneles visuales

- Publica un panel público de tienda en el canal actual con /shop panel. Incluye productos destacados, selector para comprar, vista privada del carrito, vista privada de pedidos y botón para actualizar el catálogo.
- Abre /botconfig panel para configurar canales y rol con selectores de Discord y alternar AutoMod, bienvenida y autorol. El panel de administración es efímero y solo aplica cambios a administradores.
- El panel /ticket setup imita el formato del Centro de Soporte de la referencia: selección de idioma (Español o English) seguida de Soporte, Reemplazo o Pedido no recibido; usa emojis personalizados y conserva el flujo de compras independiente. Incluye formularios bilingües, ayuda rápida, Mis tickets y banner HTTPS opcional.
- Los paneles persistentes de tienda se recuperan en el arranque mediante los IDs guardados en shop_panels.json; el directorio DATASHOP_DATA_DIR debe mantenerse en almacenamiento persistente del hosting para sobrevivir a reemplazos de contenedor.

## Panel de reputación

- Panel de reputación: usa `/legit` para publicar el panel de legitimidad. El contador comienza en 19 confirmaciones iniciales y aumenta con cada nuevo voto «Sí»; cada miembro puede cambiar su voto y solo se cuenta su respuesta actual. Los paneles antiguos sin cifra inicial se actualizan a 19 al restaurarse. El bot necesita almacenamiento persistente para conservar el registro entre despliegues.

## Sistema de verificación\n\nConfigura y publica el panel con /verify setup @rol-verificado #verificacion. El bot exige un rol básico sin permisos de administración o moderación y comprueba que su propio rol esté por encima del rol elegido. Los botones usan una vista persistente, por lo que siguen funcionando después de reiniciar el bot. Usa /verify panel para volver a publicar el panel, /verify status para consultar la configuración y /verify off para desactivar la entrega de roles.\n\n## Sistema de tickets

El panel persistente primero solicita el idioma (Español o English) y después ofrece Soporte, Reemplazo o Pedido no recibido. Abre un formulario de asunto y descripción traducido al idioma elegido. Los valores antiguos de ticket se conservan por compatibilidad. Cada usuario tiene un límite configurable de tickets abiertos, hay lista de bloqueo, rutas de categoría/rol por tipo, prioridades, reclamaciones, transferencia, notas internas privadas, respuestas predefinidas por servidor, recordatorios programados, autocierre por inactividad configurable por ticket (desactivado por defecto), botones para bloquear/desbloquear respuestas y valoración por DM persistente tras reinicios. Las transcripciones se generan en HTML con escape de contenido no confiable y límite de tamaño. La eliminación requiere guardar primero una transcripción en el canal de logs; si falla el archivado, el ticket no se borra.

Puedes configurar categoría, rol y banner HTTPS desde /ticket setup; el parámetro banner_url es opcional. Para el prefijo usa !ticket setup #categoría @rol https://enlace-de-imagen. Si no se indica categoría, el bot crea una categoría de tickets cuando haga falta. Los permisos efectivos también dependen de los permisos y la jerarquía de roles del bot en Discord.

## Tienda y pedidos

El catálogo admite nombre, precio, descripción, imagen e inventario. /shop browse abre un menú interactivo con selector de producto y formulario de cantidad; el pedido se crea mediante la misma función validada que /shop order. El carrito permite acumular varios productos y crea un pedido por línea en un checkout común, comprobando todo el stock bajo el mismo bloqueo de inventario. Los pedidos guardan una copia del producto, el total y su estado; el inventario se reserva al crear un pedido y se devuelve si el pedido se cancela. Solo el personal autorizado puede cambiar estados o consultar todos los pedidos.

Los métodos añadidos mediante /shop payment son texto informativo. **No existe integración con una pasarela de pagos**: el equipo debe verificar los cobros fuera del bot y marcar el pedido como pagado únicamente después de comprobarlos. Los pedidos usan un bloqueo asíncrono para serializar las reservas de inventario dentro del proceso, y los estados siguen el flujo pending → paid → completed o pending → cancelled; los pedidos pagados no se cancelan como si fueran reembolsos. Por defecto, los pedidos pendientes caducan tras 24 horas y devuelven el stock; el personal puede cambiar el plazo con /shop order-expiry (0 lo desactiva, 5–10080 minutos lo configura). Las imágenes del catálogo se administran con /shop image ID URL y se retiran usando /shop image ID off. No solicites contraseñas, tokens, números completos de tarjetas ni otros secretos por Discord.

## Registro y AutoMod

Configura un canal con /botconfig logs para registrar entradas y salidas de miembros, cambios de apodo y roles, mensajes editados o eliminados y acciones de AutoMod. El registro no permite recuperar mensajes eliminados completos a menos que el evento entregue el contenido al bot.

Activa el filtro con /botconfig automod true. El filtro puede eliminar invitaciones de Discord, mensajes que coincidan con frases configuradas y flood repetitivo. Añade y quita frases con /botconfig blockword-add y /botconfig blockword-remove. La detección de flood usa una regla básica y puede necesitar ajustes según el ritmo de tu comunidad.

El módulo de participación añade estado AFK por servidor, recordatorios persistentes, experiencia con cooldown, ranking de niveles y sorteos gratuitos que recuperan su fecha final al reiniciar el proceso. Los sorteos no requieren compra para participar.

## Configuración y alojamiento

Variables básicas: DISCORD_TOKEN, GUILD_ID, COMMAND_SYNC_SCOPE, BOT_PREFIX, PORT, DATASHOP_DATA_DIR y STORE_CURRENCY. COMMAND_SYNC_SCOPE admite auto, guild o global: auto usa comandos por servidor cuando existe GUILD_ID y globales cuando no existe. En modo guild se limpian los registros globales antiguos; en modo global se limpian los registros antiguos del GUILD_ID indicado. No se hace fallback automático a otro scope cuando el ID es incorrecto, para evitar que aparezcan comandos duplicados. Los valores opcionales de canales y roles se documentan en .env.example.

Para Render, el repositorio incluye render.yaml:
- Runtime: Python 3.12.10
- Build Command: python -m pip install --upgrade pip && python -m pip install -r requirements.txt
- Start Command: python main.py
- Health Check: /health
- Disco persistente montado en /var/data con DATASHOP_DATA_DIR=/var/data

Configura DISCORD_TOKEN en el panel privado de Render. GUILD_ID es opcional; al dejarlo vacío, COMMAND_SYNC_SCOPE=auto registra comandos globales. Si defines GUILD_ID, auto registra comandos en ese servidor y retira los comandos globales antiguos. Revisa el coste del plan y del disco persistente antes de aplicar el Blueprint.

## Alcance conocido

- La información se guarda en archivos JSON por servidor y requiere un disco persistente en hosting.
- No se procesan pagos reales ni se verifican automáticamente transferencias.
- El AutoMod del bot no sustituye las funciones nativas de seguridad de Discord ni un sistema completo anti-raid. Las valoraciones del ticket se guardan como datos por servidor y las vistas de valoración pendientes se restauran durante el arranque cuando el ticket sigue disponible.
- Los comandos de moderación dependen de los permisos de Discord y de la jerarquía de roles.
