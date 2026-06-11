INSERT INTO users (
  name,
  email,
  password_hash,
  role,
  photo_url,
  identity_document_url,
  verification_status,
  verified_at
) VALUES
  (
    'Admin User',
    'admin',
    SHA2('welcome123', 256),
    'admin',
    NULL,
    NULL,
    'approved',
    NOW()
  ),
  (
    'Maya Rao',
    'maya@example.com',
    SHA2('travel123', 256),
    'user',
    'https://images.unsplash.com/photo-1508214751196-bcfd4ca60f91?auto=format&fit=crop&w=240&q=80',
    'driver_license_maya.pdf',
    'approved',
    NOW()
  ),
  (
    'Alex Chen',
    'alex.chen@example.com',
    SHA2('travel123', 256),
    'user',
    'https://images.unsplash.com/photo-1500648767791-00dcc994a43e?auto=format&fit=crop&w=240&q=80',
    'passport_alex.pdf',
    'approved',
    NOW()
  ),
  (
    'Sofia Martins',
    'sofia@example.com',
    SHA2('travel123', 256),
    'user',
    'https://images.unsplash.com/photo-1494790108377-be9c29b29330?auto=format&fit=crop&w=240&q=80',
    'driver_license_sofia.pdf',
    'pending',
    NULL
  );

INSERT INTO travel_ideas (
  user_id,
  city,
  activity,
  start_time,
  duration_minutes,
  expires_at,
  status
) VALUES
  (
    (SELECT id FROM users WHERE email = 'maya@example.com'),
    'Paris',
    'Museum',
    DATE_ADD(NOW(), INTERVAL 7 DAY),
    180,
    DATE_ADD(NOW(), INTERVAL 7 DAY) + INTERVAL 180 MINUTE,
    'active'
  ),
  (
    (SELECT id FROM users WHERE email = 'maya@example.com'),
    'Paris',
    'Park',
    DATE_ADD(NOW(), INTERVAL 8 DAY),
    120,
    DATE_ADD(NOW(), INTERVAL 8 DAY) + INTERVAL 120 MINUTE,
    'active'
  ),
  (
    (SELECT id FROM users WHERE email = 'alex.chen@example.com'),
    'Paris',
    'Museum',
    DATE_ADD(NOW(), INTERVAL 7 DAY) + INTERVAL 60 MINUTE,
    120,
    DATE_ADD(NOW(), INTERVAL 7 DAY) + INTERVAL 180 MINUTE,
    'active'
  ),
  (
    (SELECT id FROM users WHERE email = 'sofia@example.com'),
    'Rome',
    'Food',
    DATE_ADD(NOW(), INTERVAL 3 DAY),
    120,
    DATE_ADD(NOW(), INTERVAL 3 DAY) + INTERVAL 120 MINUTE,
    'active'
  ),
  (
    (SELECT id FROM users WHERE email = 'maya@example.com'),
    'Barcelona',
    'Walking Tour',
    DATE_SUB(NOW(), INTERVAL 2 DAY),
    120,
    DATE_SUB(NOW(), INTERVAL 2 DAY) + INTERVAL 120 MINUTE,
    'inactive'
  );

INSERT INTO matches (
  user_a_id,
  user_b_id,
  travel_idea_a_id,
  travel_idea_b_id
) VALUES (
  (SELECT id FROM users WHERE email = 'maya@example.com'),
  (SELECT id FROM users WHERE email = 'alex.chen@example.com'),
  (SELECT id FROM travel_ideas WHERE user_id = (SELECT id FROM users WHERE email = 'maya@example.com') AND city = 'Paris' AND activity = 'Museum' LIMIT 1),
  (SELECT id FROM travel_ideas WHERE user_id = (SELECT id FROM users WHERE email = 'alex.chen@example.com') AND city = 'Paris' AND activity = 'Museum' LIMIT 1)
);
