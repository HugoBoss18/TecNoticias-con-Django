-- docker/db/01-legacy.sql
-- Lo ejecuta MariaDB solo la primera vez que se crea el volumen.
-- legacy: respaldo del sistema anterior, solo para el comando importar_legacy.
CREATE DATABASE IF NOT EXISTS legacy CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
GRANT ALL PRIVILEGES ON legacy.* TO 'tecno'@'%';
-- Bases temporales que crea "manage.py test" (test_tecno).
GRANT ALL PRIVILEGES ON `test\_%`.* TO 'tecno'@'%';
FLUSH PRIVILEGES;
