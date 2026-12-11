CREATE DATABASE IF NOT EXISTS petcare;

USE petcare;
CREATE TABLE IF NOT EXISTS tutores (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nome VARCHAR(100) NOT NULL,
    telefone VARCHAR(20) NOT NULL,
    email VARCHAR(150) NOT NULL UNIQUE
);
CREATE TABLE IF NOT EXISTS pets (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nome VARCHAR(60) NOT NULL,
    especie VARCHAR(20) NOT NULL,
    raca VARCHAR(80) NULL,
    data_nascimento DATE NOT NULL,
    peso_kg DECIMAL(6,2) NOT NULL,
    tutor_id INT NOT NULL,

    FOREIGN KEY (tutor_id)
        REFERENCES tutores(id)
        ON DELETE RESTRICT
);
CREATE TABLE IF NOT EXISTS usuarios (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nome VARCHAR(100) NOT NULL,
    email VARCHAR(150) NOT NULL UNIQUE,
    senha_hash VARCHAR(255) NOT NULL
);
CREATE TABLE IF NOT EXISTS tokens (
    id INT AUTO_INCREMENT PRIMARY KEY,
    usuario_id INT NOT NULL,
    token VARCHAR(255) NOT NULL UNIQUE,
    expira_em DATETIME NOT NULL,

    FOREIGN KEY (usuario_id)
        REFERENCES usuarios(id)
        ON DELETE CASCADE
);
INSERT INTO tutores (nome, telefone, email) VALUES
('Carlos Oliveira', '61988881111', 'carlos@email.com'),
('Ana Souza', '61988882222', 'ana@email.com'),
('Mariana Costa', '61988883333', 'mariana@email.com'),
('Pedro Santos', '61988884444', 'pedro@email.com'),
('Juliana Lima', '61988885555', 'juliana@email.com');
INSERT INTO pets
(nome, especie, raca, data_nascimento, peso_kg, tutor_id)
VALUES
('Thor', 'cachorro', 'Golden Retriever', '2022-03-15', 28.50, 1),
('Mel', 'gato', 'Persa', '2023-06-10', 4.20, 2),
('Bob', 'cachorro', 'Labrador', '2021-09-20', 32.00, 1),
('Luna', 'gato', 'Siamês', '2024-01-05', 3.80, 3),
('Piu', 'ave', 'Calopsita', '2023-08-12', 0.12, 4),
('Nina', 'roedor', 'Hamster Sírio', '2025-02-18', 0.15, 5),
('Max', 'cachorro', 'Poodle', '2022-11-30', 8.50, 2),
('Mimi', 'gato', 'Persa', '2021-07-22', 5.10, 3),
('Sol', 'ave', 'Canário', '2024-05-14', 0.03, 4),
('Rex', 'cachorro', 'Pastor Alemão', '2020-12-01', 35.00, 5);
INSERT INTO usuarios (nome, email, senha_hash)
VALUES (
    'Funcionário PetCare',
    'funcionario@petcare.com',
    '$2b$12$YWkFBTuTemgTWXXodVzpfuZ20T5fhMfMpEeYQ097XKk5nle0XUCIK'
);