PRAGMA foreign_keys = ON;

CREATE TABLE countries (
    country_id INTEGER PRIMARY KEY,
    country_name TEXT NOT NULL UNIQUE,
    currency_code TEXT NOT NULL CHECK (length(currency_code) = 3)
);

CREATE TABLE hotels (
    hotel_id INTEGER PRIMARY KEY,
    country_id INTEGER NOT NULL,
    hotel_name TEXT NOT NULL,
    city TEXT NOT NULL,
    stars INTEGER NOT NULL CHECK (stars BETWEEN 1 AND 5),
    address TEXT NOT NULL,
    FOREIGN KEY (country_id) REFERENCES countries(country_id)
        ON UPDATE CASCADE ON DELETE RESTRICT
);

CREATE TABLE tours (
    tour_id INTEGER PRIMARY KEY,
    hotel_id INTEGER NOT NULL,
    tour_name TEXT NOT NULL,
    start_date TEXT NOT NULL,
    end_date TEXT NOT NULL,
    duration_days INTEGER NOT NULL CHECK (duration_days > 0),
    price_per_person NUMERIC NOT NULL CHECK (price_per_person > 0),
    seats_total INTEGER NOT NULL CHECK (seats_total > 0),
    FOREIGN KEY (hotel_id) REFERENCES hotels(hotel_id)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    CHECK (end_date > start_date)
);

CREATE TABLE clients (
    client_id INTEGER PRIMARY KEY,
    full_name TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    phone TEXT NOT NULL UNIQUE
);

CREATE TABLE bookings (
    booking_id INTEGER PRIMARY KEY,
    client_id INTEGER NOT NULL,
    tour_id INTEGER NOT NULL,
    booked_at TEXT NOT NULL,
    people_count INTEGER NOT NULL CHECK (people_count BETWEEN 1 AND 9),
    booking_status TEXT NOT NULL
        CHECK (booking_status IN ('нова', 'підтверджена', 'скасована')),
    FOREIGN KEY (client_id) REFERENCES clients(client_id)
        ON UPDATE CASCADE ON DELETE RESTRICT,
    FOREIGN KEY (tour_id) REFERENCES tours(tour_id)
        ON UPDATE CASCADE ON DELETE RESTRICT
);

CREATE TABLE payments (
    payment_id INTEGER PRIMARY KEY,
    booking_id INTEGER NOT NULL,
    paid_at TEXT NOT NULL,
    amount NUMERIC NOT NULL CHECK (amount > 0),
    payment_method TEXT NOT NULL
        CHECK (payment_method IN ('картка', 'переказ', 'готівка')),
    payment_status TEXT NOT NULL
        CHECK (payment_status IN ('успішна', 'очікує', 'повернена')),
    FOREIGN KEY (booking_id) REFERENCES bookings(booking_id)
        ON UPDATE CASCADE ON DELETE RESTRICT
);

INSERT INTO countries(country_id, country_name, currency_code) VALUES
    (1, 'Україна', 'UAH'), (2, 'Польща', 'PLN'), (3, 'Італія', 'EUR');

INSERT INTO hotels(hotel_id, country_id, hotel_name, city, stars, address) VALUES
    (1, 1, 'Карпатський двір', 'Яремче', 3, 'вул. Свободи, 12'),
    (2, 1, 'Львівська брама', 'Львів', 4, 'пл. Данила Галицького, 4'),
    (3, 2, 'Вісла Резиденс', 'Краків', 4, 'вул. Гродська, 18'),
    (4, 2, 'Балтійський берег', 'Гданськ', 3, 'вул. Довга, 21'),
    (5, 3, 'Рома Центро', 'Рим', 4, 'вул. Націонале, 44');

INSERT INTO tours(tour_id, hotel_id, tour_name, start_date, end_date, duration_days, price_per_person, seats_total) VALUES
    (1, 1, 'Вихідні в Карпатах', '2027-01-15', '2027-01-18', 3, 6200, 18),
    (2, 2, 'Львів за три дні', '2027-02-12', '2027-02-15', 3, 5400, 16),
    (3, 3, 'Краків і Величка', '2027-03-20', '2027-03-24', 4, 11800, 20),
    (4, 4, 'Гданськ: море та місто', '2027-06-05', '2027-06-10', 5, 14200, 14),
    (5, 5, 'Римська класика', '2027-04-10', '2027-04-15', 5, 22700, 12),
    (6, 1, 'Літній маршрут Карпатами', '2027-07-03', '2027-07-08', 5, 8900, 22);

INSERT INTO clients(client_id, full_name, email, phone) VALUES
    (1, 'Олена Марченко', 'olena.marchenko@example.test', '+380501110101'),
    (2, 'Андрій Коваль', 'andrii.koval@example.test', '+380501110102'),
    (3, 'Ірина Бондар', 'iryna.bondar@example.test', '+380501110103'),
    (4, 'Тарас Мельник', 'taras.melnyk@example.test', '+380501110104');

INSERT INTO bookings(booking_id, client_id, tour_id, booked_at, people_count, booking_status) VALUES
    (1, 1, 1, '2026-12-01', 2, 'підтверджена'),
    (2, 2, 3, '2026-12-02', 1, 'підтверджена'),
    (3, 3, 5, '2026-12-03', 2, 'нова'),
    (4, 4, 2, '2026-12-04', 3, 'підтверджена'),
    (5, 1, 6, '2026-12-05', 1, 'нова'),
    (6, 2, 4, '2026-12-06', 2, 'скасована');

INSERT INTO payments(payment_id, booking_id, paid_at, amount, payment_method, payment_status) VALUES
    (1, 1, '2026-12-01', 6200, 'картка', 'успішна'),
    (2, 1, '2026-12-02', 6200, 'переказ', 'успішна'),
    (3, 2, '2026-12-02', 11800, 'картка', 'успішна'),
    (4, 3, '2026-12-03', 5000, 'картка', 'очікує'),
    (5, 4, '2026-12-04', 10000, 'переказ', 'успішна'),
    (6, 4, '2026-12-05', 6200, 'картка', 'успішна'),
    (7, 6, '2026-12-06', 1000, 'картка', 'повернена');
