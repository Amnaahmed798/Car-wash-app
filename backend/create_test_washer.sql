-- Create a test washer account
-- Email: washer@test.com
-- Password: test123 (will be hashed by the application)

INSERT INTO users (id, email, full_name, password_hash, role, status, email_verified, phone_number, service_area, created_at, updated_at)
VALUES (
  '11111111-1111-1111-1111-111111111111',
  'washer@test.com',
  'Test Washer',
  '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/Lew4BPswSIRdEo9Qm', -- 'test123'
  'WASHER',
  'ACTIVE',
  true,
  '1234567890',
  'Riyadh',
  NOW(),
  NOW()
) ON CONFLICT (email) DO NOTHING;

-- Also create a sample assignment for this washer if any bookings exist
-- (Optional: will be populated when admin assigns)
