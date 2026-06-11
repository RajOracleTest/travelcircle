CREATE TABLE users (
  id INT AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(120) NOT NULL,
  email VARCHAR(255) NOT NULL UNIQUE,
  password_hash CHAR(64) NOT NULL,
  role ENUM('user', 'admin') NOT NULL DEFAULT 'user',
  photo_url VARCHAR(500),
  identity_document_url VARCHAR(500),
  verification_status ENUM('pending', 'approved', 'rejected') NOT NULL DEFAULT 'pending',
  verified_by_admin_id INT NULL,
  verified_at DATETIME NULL,
  rejection_reason VARCHAR(500) NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_users_verified_by FOREIGN KEY (verified_by_admin_id) REFERENCES users(id)
);

CREATE TABLE travel_ideas (
  id INT AUTO_INCREMENT PRIMARY KEY,
  user_id INT NOT NULL,
  city VARCHAR(120) NOT NULL,
  activity VARCHAR(80) NOT NULL,
  start_time DATETIME NOT NULL,
  duration_minutes INT NOT NULL,
  expires_at DATETIME NOT NULL,
  status ENUM('active', 'inactive') NOT NULL DEFAULT 'active',
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_travel_ideas_user FOREIGN KEY (user_id) REFERENCES users(id)
);

CREATE TABLE matches (
  id INT AUTO_INCREMENT PRIMARY KEY,
  user_a_id INT NOT NULL,
  user_b_id INT NOT NULL,
  travel_idea_a_id INT NOT NULL,
  travel_idea_b_id INT NOT NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_matches_user_a FOREIGN KEY (user_a_id) REFERENCES users(id),
  CONSTRAINT fk_matches_user_b FOREIGN KEY (user_b_id) REFERENCES users(id),
  CONSTRAINT fk_matches_idea_a FOREIGN KEY (travel_idea_a_id) REFERENCES travel_ideas(id),
  CONSTRAINT fk_matches_idea_b FOREIGN KEY (travel_idea_b_id) REFERENCES travel_ideas(id),
  CONSTRAINT uq_match_pair UNIQUE (travel_idea_a_id, travel_idea_b_id)
);

CREATE TABLE verification_audit_logs (
  id INT AUTO_INCREMENT PRIMARY KEY,
  user_id INT NOT NULL,
  admin_id INT NOT NULL,
  action ENUM('approved', 'rejected') NOT NULL,
  note VARCHAR(500),
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_audit_user FOREIGN KEY (user_id) REFERENCES users(id),
  CONSTRAINT fk_audit_admin FOREIGN KEY (admin_id) REFERENCES users(id)
);

CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_status ON users(verification_status);
CREATE INDEX idx_ideas_match ON travel_ideas(city, activity, start_time, expires_at, status);
