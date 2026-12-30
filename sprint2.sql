USE lost_and_found;

ALTER TABLE item
  ADD returned_at DATETIME NULL,
  ADD removed_at DATETIME NULL;

CREATE TABLE claim (
  id INT AUTO_INCREMENT PRIMARY KEY,
  item_id INT NOT NULL,
  proof VARCHAR(500) NOT NULL,
  contact VARCHAR(100) NOT NULL,
  decision ENUM('Pending','Approved','Rejected') NOT NULL DEFAULT 'Pending',
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  decided_at DATETIME NULL,
  FOREIGN KEY (item_id) REFERENCES item(id)
);
