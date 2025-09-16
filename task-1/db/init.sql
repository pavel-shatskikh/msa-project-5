CREATE TABLE IF NOT EXISTS orders (
  id SERIAL PRIMARY KEY,
  user_id INT NOT NULL,
  amount NUMERIC(10,2) NOT NULL,
  status VARCHAR(32) NOT NULL,
  updated_at TIMESTAMP NOT NULL DEFAULT NOW()
);

INSERT INTO orders (user_id, amount, status) VALUES
(1, 123.00, 'PAID'),
(2,  10.00, 'REFUNDED'),
(3,  321.00, 'PAID');
