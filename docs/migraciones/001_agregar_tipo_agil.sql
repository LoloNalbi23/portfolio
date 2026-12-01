-- Ejecutar una sola vez en una base existente, antes de desplegar el código
-- que permite habilidades tipo 'agil'. No borra ni recrea tablas o registros.
ALTER TABLE habilidad
    MODIFY COLUMN tipo ENUM('dura', 'agil', 'blanda', 'idioma') NOT NULL;
