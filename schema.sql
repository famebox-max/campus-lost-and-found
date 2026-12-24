CREATE DATABASE IF NOT EXISTS lost_and_found CHARACTER SET utf8mb4;
USE lost_and_found;

CREATE TABLE item (
  id INT AUTO_INCREMENT PRIMARY KEY,
  title VARCHAR(100) NOT NULL,
  description VARCHAR(500) NOT NULL,
  category ENUM('Bags','Electronics','Keys','Cards and IDs','Books','Clothing','Other') NOT NULL,
  place ENUM('Library','Main gate','Cafeteria','Lecture hall','Sports field','Other') NOT NULL,
  date_found DATE NOT NULL,
  nickname VARCHAR(50) NULL,
  photo_filename VARCHAR(100) NULL,
  status ENUM('Lost','Found','Returned') NOT NULL DEFAULT 'Found',
  contact VARCHAR(100) NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
);
