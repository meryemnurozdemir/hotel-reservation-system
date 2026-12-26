CREATE TABLE guest (
 guest_id SERIAL PRIMARY KEY,
 first_name VARCHAR(20) NOT NULL,
 last_name VARCHAR(20) NOT NULL,
 email VARCHAR(50) UNIQUE NOT NULL,
 phone VARCHAR(20)
);

CREATE TABLE employee (
 employee_id SERIAL PRIMARY KEY,
 first_name VARCHAR(50) NOT NULL,
 last_name VARCHAR(50) NOT NULL,
 position VARCHAR(50) NOT NULL
);

CREATE TABLE room_category (
 category_id SERIAL PRIMARY KEY,
 category_name VARCHAR(50) NOT NULL,
 price_per_night NUMERIC(10, 2) NOT NULL
);

CREATE TABLE room (
 room_id SERIAL PRIMARY KEY,
 room_number VARCHAR(10) UNIQUE NOT NULL,
 category_id INT NOT NULL,
 FOREIGN KEY (category_id) REFERENCES room_category(category_id)
);

CREATE TABLE reservation (
 reservation_id SERIAL PRIMARY KEY,
 guest_id INT NOT NULL,
 room_id INT NOT NULL,
 employee_id INT NOT NULL,
 check_in_date DATE NOT NULL,
 check_out_date DATE NOT NULL,
 status VARCHAR(20) DEFAULT 'Confirmed',
 FOREIGN KEY (guest_id) REFERENCES guest(guest_id),
 FOREIGN KEY (room_id) REFERENCES room(room_id),
 FOREIGN KEY (employee_id) REFERENCES employee(employee_id)
);

CREATE TABLE payment (
 payment_id SERIAL PRIMARY KEY,
 reservation_id INT NOT NULL,
 amount NUMERIC(10, 2) NOT NULL,
 payment_date DATE NOT NULL DEFAULT CURRENT_DATE,
 FOREIGN KEY (reservation_id) REFERENCES reservation(reservation_id)
);

SELECT reservation_id
FROM reservation
WHERE room_id = %s
  AND status != 'Cancelled'
  AND check_in_date < %s
  AND check_out_date > %s;