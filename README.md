# Tec Noticias

Sistema de noticias del Instituto Tecnológico de La Laguna, hecho con Django. Tiene dos partes:

- **Portal público**: donde la comunidad tecnológica lee y busca las noticias.
- **Panel de administración**: donde el personal autorizado redacta, publica y organiza las noticias.

## Índice

1. [Funciones](#funciones)
2. [Roles](#roles)
3. [Tecnologías](#tecnologías)
4. [Estructura del proyecto](#estructura-del-proyecto)
5. [Variables de entorno](#variables-de-entorno)
6. [Instalación con Docker (desarrollo)](#instalación-con-docker-desarrollo)
7. [Importar noticias de un respaldo anterior (opcional)](#importar-noticias-de-un-respaldo-anterior-opcional)
8. [Instalación sin Docker (producción)](#instalación-sin-docker-producción)
9. [Pruebas](#pruebas)
10. [Seguridad](#seguridad)
11. [Créditos](#créditos)

## Funciones

### Portal público

Solo muestra noticias publicadas; un borrador responde con error 404.

- Portada con la noticia más reciente destacada.
- Búsqueda por texto (título e introducción) y por rango de fechas, sin recargar la página (AJAX).
- Scroll infinito, en bloques de 12 noticias.
- Página de cada noticia con portada, galería, visor de fotos y datos de redacción.
- Enlaces a la noticia anterior y a la siguiente.
- Contador de lecturas. El total se consulta en el panel, al editar la noticia.
- Página "Acerca de".

### Panel

- Inicio de sesión para el personal y cambio de contraseña propia.
- Lista de noticias con totales, filtros por texto, número, fechas y estado, y scroll infinito en bloques de 15.
- Interruptor para publicar o pasar a borrador sin recargar la página.
- Publicador de una sola pantalla con el editor TinyMCE.
- Hasta 20 imágenes por noticia, de 10 MB cada una, en JPG, PNG, WEBP o GIF. La primera es la portada. Las imágenes se suben solo al publicar: si se cancela, no queda nada en el servidor.
- Vista previa antes de publicar.
- Datos de redacción (edición, redacción, fotografía y webmaster) que cada usuario puede guardar como predeterminados.
- Categorías, en una pantalla propia (`/panel/categorias/`) solo para administradores:
  - Lista con el número de noticias que usa cada una.
  - Crear y editar. Si el slug se deja vacío, se genera con el nombre.
  - Eliminar, con confirmación. Las noticias que la usaban no se borran: quedan sin categoría.
- Administración de usuarios y roles.

Una noticia nueva se publica al guardarla. Para dejarla como borrador, apaga su interruptor "Publicada" en la lista.

El portal y el panel tienen tema claro, oscuro y automático (según el sistema operativo).

## Roles

| Acción | Administrador | Redactor |
| --- | --- | --- |
| Entrar al panel y ver la lista completa de noticias | Sí | Sí |
| Crear y publicar noticias | Sí | Sí |
| Editar, publicar, despublicar o eliminar noticias propias | Sí | Sí |
| Editar, publicar, despublicar o eliminar noticias de otros | Sí | No |
| Guardar sus datos de redacción predeterminados | Sí | Sí |
| Cambiar su propia contraseña | Sí | Sí |
| Crear y editar usuarios, cambiar roles y restablecer contraseñas | Sí | No |
| Ver, crear, editar y eliminar categorías | Sí | No |
| Usar el admin de Django | Sí | No |

Las noticias sin autor, como las importadas de un respaldo, solo las puede editar un administrador.

El administrador maneja las categorías desde el panel, en **Administración > Categorías**. Un redactor no puede entrar a esa pantalla, pero sí elegir una categoría al escribir su noticia.

El administrador maneja a los usuarios desde el panel, en **Administración > Usuarios**, con estas reglas:

- Siempre debe quedar al menos un administrador activo.
- Nadie puede cambiar su propio rol ni desactivar su propia cuenta.
- Desde el panel, los usuarios se desactivan en lugar de borrarse. Una cuenta desactivada ya no puede entrar, pero sus noticias se conservan.

El usuario que crea `createsuperuser` siempre es administrador.

## Tecnologías

| Componente | Versión | Uso |
| --- | --- | --- |
| Python | 3.12 | Lenguaje (imagen `python:3.12-slim`) |
| Django | 5.2 (`>=5.2,<5.3`) | Framework web |
| MariaDB | 11.4 en Docker | Base de datos |
| mysqlclient | `>=2.2` | Conexión con MariaDB |
| Pillow | `>=11` | Validación de imágenes |
| nh3 | `>=0.2` | Limpieza del HTML de las noticias |
| environs | `>=14` | Lectura del archivo `.env` |
| django-crispy-forms | `>=2.4` | Formularios |
| crispy-bootstrap5 | `>=2025.6` | Formularios con Bootstrap 5 |

Django 5.2 necesita **MariaDB 10.5 o posterior**.

La interfaz usa archivos locales, guardados en `static/vendor/`. No depende de ningún CDN:

| Librería | Versión | Licencia | Archivo de licencia |
| --- | --- | --- | --- |
| Bootstrap | 5.3.9 | MIT | `static/vendor/bootstrap/LICENSE` |
| Bootstrap Icons | 1.13.2 | MIT | `static/vendor/bootstrap-icons/LICENSE` |
| TinyMCE | 7.9.3 | GPL versión 2 o posterior | `static/vendor/tinymce/license.md` |

## Estructura del proyecto

```text
tecnoticias-django/
├── config/            Configuración de Django: settings.py, urls.py, wsgi.py y asgi.py
├── cuentas/           Usuarios, roles, inicio de sesión y contraseñas
├── noticias/          Modelos (noticia, foto, categoría), portal público, limpieza del HTML e importador
├── panel/             Lista de noticias, publicador y permisos del panel
├── paginas/           Páginas sueltas del portal ("Acerca de")
├── plantillas/        Plantillas HTML de todo el sitio
├── static/            CSS, JavaScript, imágenes de la interfaz y librerías (vendor/)
├── docker/            Script SQL que prepara la base la primera vez
├── data/              Respaldo anterior e imágenes por importar (opcional)
├── media/             Imágenes subidas desde el panel o importadas
├── compose.yaml       Servicios de desarrollo: web y db
├── Dockerfile         Imagen del servicio web
├── manage.py          Comandos de Django
└── requirements.txt   Dependencias de Python
```

Las plantillas están juntas en `plantillas/`, no dentro de cada app:

- `_base.html` es la plantilla de la que heredan casi todas las páginas.
- Cada app tiene su carpeta: `cuentas/`, `noticias/`, `paginas/` y `panel/`. El inicio de sesión está en `registration/`.
- Los nombres que empiezan con `_` son parciales, es decir, fragmentos que se incluyen en otras plantillas. Por ejemplo, `noticias/_tarjeta.html`.
- `403.html`, `404.html` y `500.html` son las páginas de error.

## Variables de entorno

Se definen en un archivo `.env` en la raíz del proyecto. El archivo `.env.ejemplo` las trae todas, con su valor para desarrollo y para producción: cópialo como `.env` y cambia cada `CAMBIA_ESTO`.

| Variable | Obligatoria | Para qué sirve | Ejemplo |
| --- | --- | --- | --- |
| `SECRET_KEY` | Sí | Clave con la que Django firma sesiones y tokens | `CAMBIA_ESTO` |
| `DEBUG` | No (`False`) | Modo de desarrollo. En producción siempre `False` | `True` |
| `ALLOWED_HOSTS` | En producción | Dominios permitidos, separados por comas. Sin ella solo acepta `localhost` y `127.0.0.1` | `noticias.ejemplo.mx` |
| `DB_NAME` | Sí | Nombre de la base de datos | `tecno` |
| `DB_USER` | Sí | Usuario de la base. Con Docker debe ser `tecno` | `tecno` |
| `DB_PASSWORD` | Sí | Contraseña de ese usuario | `CAMBIA_ESTO` |
| `DB_HOST` | No (`db`) | Servidor de la base. `db` es el servicio de Docker | `localhost` |
| `DB_PORT` | No (`3306`) | Puerto de la base | `3306` |
| `DB_LEGACY_NAME` | No (`legacy`) | Base con el respaldo anterior. Solo la usa el importador | `legacy` |
| `DB_ROOT_PASSWORD` | Solo con Docker | Contraseña de `root` de MariaDB. La usa `compose.yaml` | `CAMBIA_ESTO` |
| `PUERTO` | No (`8080`) | Puerto de tu equipo para abrir el sitio. La usa `compose.yaml` | `8080` |
| `CSRF_TRUSTED_ORIGINS` | No (vacía) | Orígenes con `https://` de los que se aceptan formularios, separados por comas | `https://noticias.ejemplo.mx` |
| `DETRAS_DE_PROXY` | No (`False`) | `True` si Nginx o Apache reciben las visitas. Django toma de ellos el protocolo y la IP del visitante | `True` |
| `USAR_HTTPS` | No (`False`) | Envía las cookies solo por HTTPS y redirige de HTTP a HTTPS | `True` |
| `HSTS_SEGUNDOS` | No (`0`) | Tiempo que el navegador recuerda que el sitio y sus subdominios solo usan HTTPS | `3600` |
| `LOG_LEVEL` | No (`INFO`) | Nivel mínimo de los mensajes en la consola | `WARNING` |
| `CACHE_CARPETA` | Con varios procesos | Carpeta compartida donde se cuentan los intentos de inicio de sesión. Vacía, usa la memoria de cada proceso | `/var/cache/tecnoticias` |

Entre paréntesis está el valor que se usa si la variable no existe. Con los valores por defecto, el sitio funciona por HTTP, como en desarrollo.

Con Docker, `DB_USER` debe ser `tecno` porque `docker/db/01-legacy.sql` le da permisos a ese nombre.

## Instalación con Docker (desarrollo)

### Requisitos

- Docker con Docker Compose.
- Una terminal Bash. En Windows, usa WSL.

Ejecuta todos los comandos desde la raíz del proyecto.

### 1. Crear el archivo `.env`

Genera una clave para `SECRET_KEY`:

```bash
python3 -c "import secrets; print(secrets.token_urlsafe(50))"
```

Crea `.env` con este contenido y cambia cada `CAMBIA_ESTO`:

```ini
SECRET_KEY=CAMBIA_ESTO
DEBUG=True
DB_NAME=tecno
DB_USER=tecno
DB_PASSWORD=CAMBIA_ESTO
DB_ROOT_PASSWORD=CAMBIA_ESTO
DB_HOST=db
```

Usa solo letras, números, guiones y guiones bajos en las contraseñas. Docker Compose y el lector de `.env` interpretan símbolos como `$` y `#`.

Define las contraseñas antes del primer arranque: MariaDB solo las toma al crear su volumen.

### 2. Construir y arrancar

```bash
docker compose build
docker compose up -d --wait
```

La imagen usa un usuario con UID y GID 1000. Si los tuyos son otros (revísalos con `id`), construye así:

```bash
docker compose build --build-arg UID=$(id -u) --build-arg GID=$(id -g)
```

### 3. Crear las tablas

```bash
docker compose exec web python manage.py migrate
```

El proyecto ya incluye sus migraciones. Ejecuta `makemigrations` solo si cambias un modelo, y después repite `migrate`:

```bash
docker compose exec web python manage.py makemigrations
```

> **Aviso:** si el servidor web arrancó antes de que existieran las migraciones, reinícialo con `docker compose restart web`.

### 4. Crear el administrador

```bash
docker compose exec web python manage.py createsuperuser
```

### 5. Abrir el sitio

| Página | Dirección |
| --- | --- |
| Portal público | <http://localhost:8080/> |
| Inicio de sesión | <http://localhost:8080/cuentas/entrar/> |
| Panel | <http://localhost:8080/panel/> |
| Admin de Django | <http://localhost:8080/admin/> |

Si definiste `PUERTO`, cambia `8080` por ese valor. El portal no muestra un enlace para iniciar sesión: entra con la dirección del panel.

### Comandos del día a día

```bash
# Prender
docker compose up -d --wait

# Apagar (la base de datos se conserva)
docker compose down

# Ver los registros del servidor web (Ctrl + C para salir)
docker compose logs -f web

# Entrar a la base de datos
docker compose exec db sh -c 'mariadb -u"$MARIADB_USER" -p"$MARIADB_PASSWORD" "$MARIADB_DATABASE"'

# Reconstruir después de cambiar requirements.txt
docker compose up -d --build --wait
```

> **Cuidado:** `docker compose down -v` borra también el volumen con toda la base de datos.

## Importar noticias de un respaldo anterior (opcional)

El comando `importar_legacy` pasa las noticias y fotos de un respaldo anterior a las tablas de este sistema. Lee una base aparte, llamada `legacy`, que Docker crea vacía la primera vez. Si no tienes un respaldo, omite esta sección.

### 1. Cargar el respaldo

Necesitas un archivo `.sql` con las tablas `tec_noticias` y `tec_fotos`. Guárdalo como `data/legacy.sql` y cárgalo en la base `legacy`:

```bash
docker compose exec -T db sh -c 'mariadb -u"$MARIADB_USER" -p"$MARIADB_PASSWORD" legacy' < data/legacy.sql
```

Antes de cargarlo, revisa que el archivo no tenga instrucciones `CREATE DATABASE` ni `USE` que apunten a otra base. Si incluye `DROP TABLE`, reemplaza las tablas que ya estén en `legacy`.

### 2. Copiar las imágenes

Pon los archivos en `data/imagenes_noticias/`. Cada uno debe llamarse con el id de su foto y su extensión, por ejemplo `128.jpg`.

### 3. Importar

```bash
docker compose exec web python manage.py importar_legacy
```

Qué hace el comando:

- Conserva los id originales de noticias y fotos.
- Conserva fechas, lecturas, datos de redacción y pies de foto.
- Deja como publicadas las noticias habilitadas en el respaldo; las demás quedan como borradores.
- Limpia el HTML del contenido.
- Copia las imágenes que encuentra a `media/noticias/`. Si falta un archivo, importa la foto y la cuenta como "sin archivo local".
- Omite las fotos sin noticia o con una extensión inválida.
- Deja las noticias sin autor ni categoría, así que solo un administrador puede editarlas.

Si ya hay noticias, el comando se detiene. Para empezar de cero:

```bash
docker compose exec web python manage.py importar_legacy --borrar
```

> **Cuidado:** `--borrar` elimina **todas** las noticias y fotos registradas, incluidas las creadas en el panel. No borra los archivos de `media/`. Haz un [respaldo](#9-respaldos) antes de usarlo.

La importación es de una sola vía. Otros sistemas que lean las tablas anteriores no verán las noticias nuevas.

## Instalación sin Docker (producción)

Esta guía sirve para un servidor propio, sin depender de un proveedor. Los ejemplos usan la carpeta `/srv/tecnoticias`, el usuario de sistema `tecnoticias` y el dominio `noticias.ejemplo.mx`; cámbialos por los tuyos. Los comandos de instalación son para Debian o Ubuntu.

### 1. Requisitos

- Python 3.12, la versión del `Dockerfile`, con soporte para entornos virtuales.
- MariaDB 10.5 o posterior.
- Nginx o Apache como proxy.
- Las librerías para compilar `mysqlclient`:

```bash
sudo apt-get update
sudo apt-get install build-essential default-libmysqlclient-dev pkg-config
```

Si Python viene de los paquetes del sistema, instala también sus paquetes de desarrollo y de entornos virtuales.

### 2. Crear la base y su usuario

Entra a MariaDB como administrador (`sudo mariadb`) y ejecuta:

```sql
CREATE DATABASE tecno CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'tecno'@'localhost' IDENTIFIED BY 'CAMBIA_ESTO';
GRANT ALL PRIVILEGES ON tecno.* TO 'tecno'@'localhost';
```

Solo si vas a importar un respaldo anterior:

```sql
CREATE DATABASE legacy CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
GRANT ALL PRIVILEGES ON legacy.* TO 'tecno'@'localhost';
```

### 3. Instalar el proyecto

Copia el proyecto a `/srv/tecnoticias`, sin el `.env` de desarrollo. El usuario `tecnoticias` debe ser dueño de la carpeta. Con ese usuario ejecuta:

```bash
cd /srv/tecnoticias
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements-produccion.txt
```

En Windows:

```powershell
cd C:\tecnoticias
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements-produccion.txt
```

`requirements-produccion.txt` incluye las dependencias del proyecto y el servidor de aplicación: Gunicorn en Linux o Waitress en Windows.

### 4. Crear el `.env` de producción

Genera una `SECRET_KEY` nueva, distinta de la de desarrollo:

```bash
python -c "import secrets; print(secrets.token_urlsafe(50))"
```

Este ejemplo es para un sitio con HTTPS detrás de Nginx o Apache:

```ini
SECRET_KEY=CAMBIA_ESTO
DEBUG=False
ALLOWED_HOSTS=noticias.ejemplo.mx
DB_NAME=tecno
DB_USER=tecno
DB_PASSWORD=CAMBIA_ESTO
DB_HOST=localhost
CSRF_TRUSTED_ORIGINS=https://noticias.ejemplo.mx
DETRAS_DE_PROXY=True
USAR_HTTPS=True
HSTS_SEGUNDOS=3600
LOG_LEVEL=INFO
CACHE_CARPETA=/var/cache/tecnoticias
```

- **`DETRAS_DE_PROXY`**: actívala solo con el proxy configurado como en el [paso 7](#7-servidor-web). Sin él, un visitante podría falsear su IP.
- **`HSTS_SEGUNDOS`**: empieza con una hora (`3600`) y, cuando compruebes que todo funciona con HTTPS, súbela a un año (`31536000`). También afecta a los subdominios de tu dominio y no se puede deshacer rápido, porque cada navegador lo recuerda.
- **`CACHE_CARPETA`**: es necesaria con Gunicorn, que usa varios procesos. El servicio del paso 6 crea la carpeta. En Windows, Waitress usa un solo proceso: quita esta línea.

En Linux, evita que otros usuarios lean el archivo:

```bash
chmod 600 .env
```

### 5. Preparar Django

Con el entorno virtual activo:

```bash
python manage.py migrate
python manage.py createsuperuser
python manage.py collectstatic
```

`collectstatic` reúne los archivos de la interfaz en `staticfiles/`. Repítelo cada vez que cambie `static/` o se actualice Django.

### 6. Servidor de aplicación

No uses `runserver` en producción. Gunicorn (Linux) o Waitress (Windows) ya quedó instalado en el paso 3.

#### Linux: Gunicorn

Para probarlo a mano, crea antes la carpeta del caché y dásela al usuario `tecnoticias`:

```bash
sudo install -d -m 700 -o tecnoticias -g tecnoticias /var/cache/tecnoticias
gunicorn config.wsgi:application --bind 127.0.0.1:8000 --workers 3 --timeout 120
```

Para dejarlo como servicio, crea `/etc/systemd/system/tecnoticias.service`:

```ini
[Unit]
Description=Tec Noticias
After=network.target mariadb.service

[Service]
User=tecnoticias
Group=tecnoticias
WorkingDirectory=/srv/tecnoticias
CacheDirectory=tecnoticias
CacheDirectoryMode=0700
ExecStart=/srv/tecnoticias/.venv/bin/gunicorn config.wsgi:application --bind 127.0.0.1:8000 --workers 3 --timeout 120
Restart=on-failure

[Install]
WantedBy=multi-user.target
```

```bash
sudo systemctl daemon-reload
sudo systemctl enable --now tecnoticias
sudo systemctl status tecnoticias
```

`CacheDirectory` crea `/var/cache/tecnoticias` con los permisos del servicio. Después de cambiar el código o el `.env`, reinicia con `sudo systemctl restart tecnoticias`. Los avisos y errores se ven con `sudo journalctl -u tecnoticias`.

#### Windows: Waitress

```powershell
waitress-serve --listen=127.0.0.1:8000 --trusted-proxy=127.0.0.1 --trusted-proxy-headers="x-forwarded-proto x-forwarded-for" config.wsgi:application
```

Para que arranque con el equipo, crea una tarea programada desde PowerShell como administrador:

```powershell
$accion = New-ScheduledTaskAction -Execute "C:\tecnoticias\.venv\Scripts\waitress-serve.exe" `
  -Argument '--listen=127.0.0.1:8000 --trusted-proxy=127.0.0.1 --trusted-proxy-headers="x-forwarded-proto x-forwarded-for" config.wsgi:application' `
  -WorkingDirectory "C:\tecnoticias"
$inicio = New-ScheduledTaskTrigger -AtStartup
$ajustes = New-ScheduledTaskSettingsSet -ExecutionTimeLimit ([TimeSpan]::Zero) -RestartCount 3 -RestartInterval (New-TimeSpan -Minutes 1)
Register-ScheduledTask -TaskName "TecNoticias" -Action $accion -Trigger $inicio -Settings $ajustes -User "NT AUTHORITY\LOCAL SERVICE"
Start-ScheduledTask -TaskName "TecNoticias"
```

La cuenta `LOCAL SERVICE` necesita permiso de lectura en el proyecto y en la instalación de Python, y de escritura en `media\`.

### 7. Servidor web

El servidor web hace tres cosas:

- Pasa las peticiones a la aplicación en `127.0.0.1:8000`.
- Sirve `/static/` desde `staticfiles/` (`STATIC_ROOT`).
- Sirve `/media/` desde `media/` (`MEDIA_ROOT`). Django solo sirve esas imágenes con `DEBUG=True`.

Su usuario necesita permiso de lectura en `staticfiles/` y `media/`, y de paso en las carpetas que las contienen.

**Límite de subida.** Una noticia puede llevar 20 imágenes de 10 MB, es decir, 200 MB en un solo envío. Los ejemplos permiten 210 MB para incluir los textos. Con un límite menor, el servidor web rechaza el envío con el error 413.

**Encabezado `X-Forwarded-Proto`.** Le indica a la aplicación que el visitante usa HTTPS. Si falta, con `USAR_HTTPS=True` el sitio se redirige a sí mismo sin fin. Gunicorn confía en él cuando el proxy está en el mismo servidor. Si está en otro, agrega `--forwarded-allow-ips` con la IP del proxy; en Waitress, cambia `--trusted-proxy`.

**Encabezado `X-Forwarded-For`.** Lleva la IP del visitante, que se usa para limitar los intentos de inicio de sesión. El proxy debe reemplazar el valor que mande el visitante, no agregarle la IP al final; si no, cualquiera podría inventar una IP y saltarse el límite. Los ejemplos ya lo hacen.

#### Nginx

```nginx
server {
    listen 80;
    server_name noticias.ejemplo.mx;
    return 301 https://$host$request_uri;
}

server {
    listen 443 ssl;
    server_name noticias.ejemplo.mx;

    ssl_certificate     /ruta/al/certificado.pem;
    ssl_certificate_key /ruta/a/la/clave.pem;

    client_max_body_size 210m;

    location /static/ {
        alias /srv/tecnoticias/staticfiles/;
    }

    location /media/ {
        alias /srv/tecnoticias/media/;
        add_header X-Content-Type-Options nosniff;
    }

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Forwarded-For $remote_addr;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_read_timeout 120s;
    }
}
```

Revisa la configuración y recárgala:

```bash
sudo nginx -t
sudo systemctl reload nginx
```

#### Apache

Activa los módulos necesarios:

```bash
sudo a2enmod proxy proxy_http headers ssl
```

```apache
<VirtualHost *:80>
    ServerName noticias.ejemplo.mx
    Redirect permanent / https://noticias.ejemplo.mx/
</VirtualHost>

<VirtualHost *:443>
    ServerName noticias.ejemplo.mx

    SSLEngine on
    SSLCertificateFile    /ruta/al/certificado.pem
    SSLCertificateKeyFile /ruta/a/la/clave.pem

    # 210 MB
    LimitRequestBody 220200960

    Alias /static/ /srv/tecnoticias/staticfiles/
    Alias /media/  /srv/tecnoticias/media/

    <Directory /srv/tecnoticias/staticfiles>
        Require all granted
    </Directory>
    <Directory /srv/tecnoticias/media>
        Options -Indexes
        Require all granted
        Header set X-Content-Type-Options nosniff
    </Directory>

    ProxyPreserveHost On
    RequestHeader set X-Forwarded-Proto "https"
    # Descarta el valor del visitante; mod_proxy pone después la IP real.
    RequestHeader unset X-Forwarded-For
    ProxyTimeout 120

    # Las exclusiones van antes de la regla general.
    ProxyPass /static/ !
    ProxyPass /media/ !
    ProxyPass / http://127.0.0.1:8000/
    ProxyPassReverse / http://127.0.0.1:8000/
</VirtualHost>
```

Revisa la configuración y reinicia Apache:

```bash
sudo apachectl configtest
sudo systemctl restart apache2
```

### 8. HTTPS

Usa un certificado válido para tu dominio, emitido por una autoridad como Let's Encrypt o por tu institución. Sin HTTPS, las contraseñas viajan sin cifrar. Programa su renovación y no abras el puerto 8000 al exterior.

`USAR_HTTPS=True` activa las cookies seguras y la redirección a HTTPS, y `HSTS_SEGUNDOS` activa HSTS. Comprueba la configuración con el entorno virtual activo:

```bash
python manage.py check --deploy
```

Con el `.env` del paso 4 solo debe quedar el aviso `security.W021`, sobre la lista de precarga (*preload*) de HSTS. Es esperado: entrar en esa lista es difícil de revertir y el proyecto no la activa. Cualquier otro aviso indica una variable que falta.

### 9. Respaldos

Respalda juntas la base de datos y la carpeta `media/`, porque las noticias dependen de ambas. Los comandos piden la contraseña de la base:

```bash
mariadb-dump --single-transaction -u tecno -p tecno > tecnoticias-$(date +%F).sql
tar -czf tecnoticias-media-$(date +%F).tar.gz -C /srv/tecnoticias media
```

Con Docker, el respaldo de la base se hace así:

```bash
docker compose exec -T db sh -c 'mariadb-dump --single-transaction -u"$MARIADB_USER" -p"$MARIADB_PASSWORD" "$MARIADB_DATABASE"' > tecnoticias-$(date +%F).sql
```

Guarda las copias fuera del servidor y de cualquier carpeta pública. Prueba de vez en cuando que se puedan restaurar.

### 10. Lista de verificación

- [ ] `DEBUG=False` y `ALLOWED_HOSTS` con el dominio real.
- [ ] `SECRET_KEY` y contraseñas nuevas, distintas de las de desarrollo.
- [ ] `check --deploy` solo muestra el aviso `security.W021`.
- [ ] `migrate`, `createsuperuser` y `collectstatic` ejecutados.
- [ ] El servicio arranca solo al reiniciar el servidor.
- [ ] El portal abre con HTTPS y se ve con sus estilos.
- [ ] El inicio de sesión funciona con HTTPS, sin error 403.
- [ ] Tras 5 intentos fallidos de inicio de sesión, el sexto muestra el bloqueo.
- [ ] Se puede publicar una noticia con varias imágenes, y estas se ven en el portal.
- [ ] El puerto 8000 y el de MariaDB no están abiertos al exterior.
- [ ] Hay respaldos programados de la base y de `media/`, y se probó restaurarlos.

## Pruebas

El proyecto tiene 15 pruebas: 8 de `panel`, 2 de `noticias` y 5 de `cuentas`.

```bash
docker compose exec web python manage.py test panel noticias cuentas
```

Django crea una base temporal con el prefijo `test_` y la borra al terminar, así que no toca tus noticias. Ejecútalas en desarrollo, no en el servidor de producción.

## Seguridad

Lo que ya hace el sistema:

- **HTML limpio**: nh3 quita scripts, eventos y enlaces peligrosos al guardar desde el panel, al importar y al mostrar la noticia.
- **Formularios protegidos**: Django exige un token CSRF en cada envío.
- **Contraseñas con hash**: nunca se guardan en texto plano. Django rechaza las muy cortas, comunes, solo numéricas o parecidas a los datos del usuario.
- **Límite de intentos**: tras 5 intentos fallidos en 15 minutos, ese usuario queda bloqueado desde esa IP, aunque escriba bien la contraseña. Los intentos caducan a los 15 minutos y entrar bien reinicia la cuenta. Vale para el panel y para el admin de Django.
- **Usuarios protegidos en el admin de Django**: no se pueden borrar, solo desactivar. Tampoco se puede desactivar ni quitar el rol o los permisos al último administrador activo.
- **Permisos por rol**: el servidor los comprueba en cada acción, no solo en los botones.
- **Imágenes validadas**: el publicador revisa con Pillow que cada archivo sea una imagen real, además de su tipo, tamaño y cantidad. Cada archivo se guarda con un nombre aleatorio.

Recomendaciones:

- No subas `.env`, `data/` ni `media/` al repositorio. El `.gitignore` del proyecto ya los excluye.
- `.gitignore` no afecta a los archivos que ya están en el repositorio. Si `.env` llegó a subirse, cambia la clave y las contraseñas que contenía.
- Cambia todos los valores `CAMBIA_ESTO` y usa contraseñas distintas en desarrollo y producción.
- Usa siempre `DEBUG=False` en producción, con HTTPS y las variables del [paso 4](#4-crear-el-env-de-producción).
- Da el rol de administrador solo a quien lo necesite y desactiva las cuentas que ya no se usen.
- Mantén actualizados Django y las demás dependencias.

## Créditos

Hecha por **Hugo Montaña** y **José González**.

Instituto Tecnológico de La Laguna.
