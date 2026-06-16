BEGIN TRANSACTION;
CREATE TABLE categories (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE
);
INSERT INTO "categories" VALUES(1,'Женская обувь');
INSERT INTO "categories" VALUES(3,'Мужская обувь');
CREATE TABLE manufacturers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE
);
INSERT INTO "manufacturers" VALUES(1,'Kari');
INSERT INTO "manufacturers" VALUES(2,'Marco Tozzi');
INSERT INTO "manufacturers" VALUES(4,'Рос');
INSERT INTO "manufacturers" VALUES(5,'Rieker');
INSERT INTO "manufacturers" VALUES(8,'Alessio Nesca');
INSERT INTO "manufacturers" VALUES(11,'CROSBY');
CREATE TABLE order_items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id INTEGER NOT NULL REFERENCES orders(id) ON DELETE CASCADE,
    product_id INTEGER NOT NULL REFERENCES products(id),
    quantity INTEGER NOT NULL CHECK(quantity > 0)
);
INSERT INTO "order_items" VALUES(1,1,1,2);
INSERT INTO "order_items" VALUES(2,1,2,2);
INSERT INTO "order_items" VALUES(3,2,3,1);
INSERT INTO "order_items" VALUES(4,2,4,1);
INSERT INTO "order_items" VALUES(5,3,5,10);
INSERT INTO "order_items" VALUES(6,3,6,10);
INSERT INTO "order_items" VALUES(7,4,7,5);
INSERT INTO "order_items" VALUES(8,4,8,4);
INSERT INTO "order_items" VALUES(9,5,1,2);
INSERT INTO "order_items" VALUES(10,5,2,2);
INSERT INTO "order_items" VALUES(11,6,3,1);
INSERT INTO "order_items" VALUES(12,6,4,1);
INSERT INTO "order_items" VALUES(13,7,5,10);
INSERT INTO "order_items" VALUES(14,7,6,10);
INSERT INTO "order_items" VALUES(15,8,7,5);
INSERT INTO "order_items" VALUES(16,8,8,4);
INSERT INTO "order_items" VALUES(17,9,9,5);
INSERT INTO "order_items" VALUES(18,9,10,1);
INSERT INTO "order_items" VALUES(19,10,11,5);
INSERT INTO "order_items" VALUES(20,10,12,5);
CREATE TABLE orders (
    id INTEGER PRIMARY KEY,
    order_date TEXT,
    delivery_date TEXT,
    pickup_point_id INTEGER NOT NULL REFERENCES pickup_points(id),
    user_id INTEGER REFERENCES users(id),
    receive_code TEXT NOT NULL,
    status TEXT NOT NULL CHECK(status IN ('Новый', 'Завершен'))
);
INSERT INTO "orders" VALUES(1,'2025-02-27','2025-04-20',1,4,'901','Завершен');
INSERT INTO "orders" VALUES(2,'2022-09-28','2025-04-21',11,1,'902','Завершен');
INSERT INTO "orders" VALUES(3,'2025-03-21','2025-04-22',2,2,'903','Завершен');
INSERT INTO "orders" VALUES(4,'2025-02-20','2025-04-23',11,3,'904','Завершен');
INSERT INTO "orders" VALUES(5,'2025-03-17','2025-04-24',2,4,'905','Завершен');
INSERT INTO "orders" VALUES(6,'2025-03-01','2025-04-25',15,1,'906','Завершен');
INSERT INTO "orders" VALUES(7,NULL,'2025-04-26',3,2,'907','Завершен');
INSERT INTO "orders" VALUES(8,'2025-03-31','2025-04-27',19,3,'908','Новый');
INSERT INTO "orders" VALUES(9,'2025-04-02','2025-04-28',5,4,'909','Новый');
INSERT INTO "orders" VALUES(10,'2025-04-03','2025-04-29',19,4,'910','Новый');
CREATE TABLE pickup_points (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    address TEXT NOT NULL UNIQUE
);
INSERT INTO "pickup_points" VALUES(1,'420151, г. Лесной, ул. Вишневая, 32');
INSERT INTO "pickup_points" VALUES(2,'125061, г. Лесной, ул. Подгорная, 8');
INSERT INTO "pickup_points" VALUES(3,'630370, г. Лесной, ул. Шоссейная, 24');
INSERT INTO "pickup_points" VALUES(4,'400562, г. Лесной, ул. Зеленая, 32');
INSERT INTO "pickup_points" VALUES(5,'614510, г. Лесной, ул. Маяковского, 47');
INSERT INTO "pickup_points" VALUES(6,'410542, г. Лесной, ул. Светлая, 46');
INSERT INTO "pickup_points" VALUES(7,'620839, г. Лесной, ул. Цветочная, 8');
INSERT INTO "pickup_points" VALUES(8,'443890, г. Лесной, ул. Коммунистическая, 1');
INSERT INTO "pickup_points" VALUES(9,'603379, г. Лесной, ул. Спортивная, 46');
INSERT INTO "pickup_points" VALUES(10,'603721, г. Лесной, ул. Гоголя, 41');
INSERT INTO "pickup_points" VALUES(11,'410172, г. Лесной, ул. Северная, 13');
INSERT INTO "pickup_points" VALUES(12,'614611, г. Лесной, ул. Молодежная, 50');
INSERT INTO "pickup_points" VALUES(13,'454311, г.Лесной, ул. Новая, 19');
INSERT INTO "pickup_points" VALUES(14,'660007, г.Лесной, ул. Октябрьская, 19');
INSERT INTO "pickup_points" VALUES(15,'603036, г. Лесной, ул. Садовая, 4');
INSERT INTO "pickup_points" VALUES(16,'394060, г.Лесной, ул. Фрунзе, 43');
INSERT INTO "pickup_points" VALUES(17,'410661, г. Лесной, ул. Школьная, 50');
INSERT INTO "pickup_points" VALUES(18,'625590, г. Лесной, ул. Коммунистическая, 20');
INSERT INTO "pickup_points" VALUES(19,'625683, г. Лесной, ул. 8 Марта');
INSERT INTO "pickup_points" VALUES(20,'450983, г.Лесной, ул. Комсомольская, 26');
INSERT INTO "pickup_points" VALUES(21,'394782, г. Лесной, ул. Чехова, 3');
INSERT INTO "pickup_points" VALUES(22,'603002, г. Лесной, ул. Дзержинского, 28');
INSERT INTO "pickup_points" VALUES(23,'450558, г. Лесной, ул. Набережная, 30');
INSERT INTO "pickup_points" VALUES(24,'344288, г. Лесной, ул. Чехова, 1');
INSERT INTO "pickup_points" VALUES(25,'614164, г.Лесной,  ул. Степная, 30');
INSERT INTO "pickup_points" VALUES(26,'394242, г. Лесной, ул. Коммунистическая, 43');
INSERT INTO "pickup_points" VALUES(27,'660540, г. Лесной, ул. Солнечная, 25');
INSERT INTO "pickup_points" VALUES(28,'125837, г. Лесной, ул. Шоссейная, 40');
INSERT INTO "pickup_points" VALUES(29,'125703, г. Лесной, ул. Партизанская, 49');
INSERT INTO "pickup_points" VALUES(30,'625283, г. Лесной, ул. Победы, 46');
INSERT INTO "pickup_points" VALUES(31,'614753, г. Лесной, ул. Полевая, 35');
INSERT INTO "pickup_points" VALUES(32,'426030, г. Лесной, ул. Маяковского, 44');
INSERT INTO "pickup_points" VALUES(33,'450375, г. Лесной ул. Клубная, 44');
INSERT INTO "pickup_points" VALUES(34,'625560, г. Лесной, ул. Некрасова, 12');
INSERT INTO "pickup_points" VALUES(35,'630201, г. Лесной, ул. Комсомольская, 17');
INSERT INTO "pickup_points" VALUES(36,'190949, г. Лесной, ул. Мичурина, 26');
CREATE TABLE products (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    article TEXT NOT NULL UNIQUE,
    name TEXT NOT NULL,
    unit_id INTEGER NOT NULL REFERENCES units(id),
    price REAL NOT NULL CHECK(price >= 0),
    supplier_id INTEGER NOT NULL REFERENCES suppliers(id),
    manufacturer_id INTEGER NOT NULL REFERENCES manufacturers(id),
    category_id INTEGER NOT NULL REFERENCES categories(id),
    discount INTEGER NOT NULL DEFAULT 0 CHECK(discount >= 0),
    stock_quantity INTEGER NOT NULL DEFAULT 0 CHECK(stock_quantity >= 0),
    description TEXT NOT NULL DEFAULT '',
    photo_path TEXT
);
INSERT INTO "products" VALUES(1,'А112Т4','Ботинки',1,4990.0,1,1,1,3,6,'Женские Ботинки демисезонные kari','assets/products/1.jpg');
INSERT INTO "products" VALUES(2,'F635R4','Ботинки',1,3244.0,2,2,1,2,13,'Ботинки Marco Tozzi женские демисезонные, размер 39, цвет бежевый','assets/products/2.jpg');
INSERT INTO "products" VALUES(3,'H782T5','Туфли',1,4499.0,1,1,3,4,5,'Туфли kari мужские классика MYZ21AW-450A, размер 43, цвет: черный','assets/products/3.jpg');
INSERT INTO "products" VALUES(4,'G783F5','Ботинки',1,5900.0,1,4,3,2,8,'Мужские ботинки Рос-Обувь кожаные с натуральным мехом','assets/products/4.jpg');
INSERT INTO "products" VALUES(5,'J384T6','Ботинки',1,3800.0,2,5,3,2,16,'B3430/14 Полуботинки мужские Rieker','assets/products/5.jpg');
INSERT INTO "products" VALUES(6,'D572U8','Кроссовки',1,4100.0,2,4,3,3,6,'129615-4 Кроссовки мужские','assets/products/6.jpg');
INSERT INTO "products" VALUES(7,'F572H7','Туфли',1,2700.0,1,2,1,2,14,'Туфли Marco Tozzi женские летние, размер 39, цвет черный','assets/products/7.jpg');
INSERT INTO "products" VALUES(8,'D329H3','Полуботинки',1,1890.0,2,8,1,4,4,'Полуботинки Alessio Nesca женские 3-30797-47, размер 37, цвет: бордовый','assets/products/8.jpg');
INSERT INTO "products" VALUES(9,'B320R5','Туфли',1,4300.0,1,5,1,2,6,'Туфли Rieker женские демисезонные, размер 41, цвет коричневый','assets/products/9.jpg');
INSERT INTO "products" VALUES(10,'G432E4','Туфли',1,2800.0,1,1,1,3,15,'Туфли kari женские TR-YR-413017, размер 37, цвет: черный','assets/products/10.jpg');
INSERT INTO "products" VALUES(11,'S213E3','Полуботинки',1,2156.0,2,11,3,3,6,'407700/01-01 Полуботинки мужские CROSBY',NULL);
INSERT INTO "products" VALUES(12,'E482R4','Полуботинки',1,1800.0,1,1,1,2,14,'Полуботинки kari женские MYZ20S-149, размер 41, цвет: черный',NULL);
INSERT INTO "products" VALUES(13,'S634B5','Кеды',1,5500.0,2,11,3,3,0,'Кеды Caprice мужские демисезонные, размер 42, цвет черный',NULL);
INSERT INTO "products" VALUES(14,'K345R4','Полуботинки',1,2100.0,2,11,3,2,3,'407700/01-02 Полуботинки мужские CROSBY',NULL);
INSERT INTO "products" VALUES(15,'O754F4','Туфли',1,5400.0,2,5,1,4,18,'Туфли женские демисезонные Rieker артикул 55073-68/37',NULL);
INSERT INTO "products" VALUES(16,'G531F4','Ботинки',1,6600.0,1,1,1,12,9,'Ботинки женские зимние ROMER арт. 893167-01 Черный',NULL);
INSERT INTO "products" VALUES(17,'J542F5','Тапочки',1,500.0,1,1,3,13,0,'Тапочки мужские Арт.70701-55-67син р.41',NULL);
INSERT INTO "products" VALUES(18,'B431R5','Ботинки',1,2700.0,2,5,3,2,5,'Мужские кожаные ботинки/мужские ботинки',NULL);
INSERT INTO "products" VALUES(19,'P764G4','Туфли',1,6800.0,1,11,1,15,15,'Туфли женские, ARGO, размер 38',NULL);
INSERT INTO "products" VALUES(20,'C436G5','Ботинки',1,10200.0,1,8,1,15,9,'Ботинки женские, ARGO, размер 40',NULL);
INSERT INTO "products" VALUES(21,'F427R5','Ботинки',1,11800.0,2,5,1,15,11,'Ботинки на молнии с декоративной пряжкой FRAU',NULL);
INSERT INTO "products" VALUES(22,'N457T5','Полуботинки',1,4600.0,1,11,1,3,13,'Полуботинки Ботинки черные зимние, мех',NULL);
INSERT INTO "products" VALUES(23,'D364R4','Туфли',1,12400.0,1,1,1,16,5,'Туфли Luiza Belly женские Kate-lazo черные из натуральной замши',NULL);
INSERT INTO "products" VALUES(24,'S326R5','Тапочки',1,9900.0,2,11,3,17,15,'Мужские кожаные тапочки "Профиль С.Дали"',NULL);
INSERT INTO "products" VALUES(25,'L754R4','Полуботинки',1,1700.0,1,1,1,2,7,'Полуботинки kari женские WB2020SS-26, размер 38, цвет: черный',NULL);
INSERT INTO "products" VALUES(26,'M542T5','Кроссовки',1,2800.0,2,5,3,18,3,'Кроссовки мужские TOFA',NULL);
INSERT INTO "products" VALUES(27,'D268G5','Туфли',1,4399.0,2,5,1,3,12,'Туфли Rieker женские демисезонные, размер 36, цвет коричневый',NULL);
INSERT INTO "products" VALUES(28,'T324F5','Сапоги',1,4699.0,1,11,1,2,5,'Сапоги замша Цвет: синий',NULL);
INSERT INTO "products" VALUES(29,'K358H6','Тапочки',1,599.0,1,5,3,20,2,'Тапочки мужские син р.41',NULL);
INSERT INTO "products" VALUES(30,'H535R5','Ботинки',1,2300.0,2,5,1,2,7,'Женские Ботинки демисезонные',NULL);
CREATE TABLE roles (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE
);
INSERT INTO "roles" VALUES(1,'Администратор');
INSERT INTO "roles" VALUES(4,'Менеджер');
INSERT INTO "roles" VALUES(7,'Авторизированный клиент');
CREATE TABLE suppliers (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE
);
INSERT INTO "suppliers" VALUES(1,'Kari');
INSERT INTO "suppliers" VALUES(2,'Обувь для вас');
CREATE TABLE units (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE
);
INSERT INTO "units" VALUES(1,'шт.');
CREATE TABLE users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    role_id INTEGER NOT NULL REFERENCES roles(id),
    full_name TEXT NOT NULL,
    login TEXT NOT NULL UNIQUE,
    password TEXT NOT NULL
);
INSERT INTO "users" VALUES(1,1,'Никифорова Весения Николаевна','94d5ous@gmail.com','uzWC67');
INSERT INTO "users" VALUES(2,1,'Сазонов Руслан Германович','uth4iz@mail.com','2L6KZG');
INSERT INTO "users" VALUES(3,1,'Одинцов Серафим Артёмович','yzls62@outlook.com','JlFRCZ');
INSERT INTO "users" VALUES(4,4,'Степанов Михаил Артёмович','1diph5e@tutanota.com','8ntwUp');
INSERT INTO "users" VALUES(5,4,'Ворсин Петр Евгеньевич','tjde7c@yahoo.com','YOyhfR');
INSERT INTO "users" VALUES(6,4,'Старикова Елена Павловна','wpmrc3do@tutanota.com','RSbvHv');
INSERT INTO "users" VALUES(7,7,'Михайлюк Анна Вячеславовна','5d4zbu@tutanota.com','rwVDh9');
INSERT INTO "users" VALUES(8,7,'Ситдикова Елена Анатольевна','ptec8ym@yahoo.com','LdNyos');
INSERT INTO "users" VALUES(9,7,'Ворсин Петр Евгеньевич','1qz4kw@mail.com','gynQMT');
INSERT INTO "users" VALUES(10,7,'Старикова Елена Павловна','4np6se@mail.com','AtnDjr');
DELETE FROM "sqlite_sequence";
INSERT INTO "sqlite_sequence" VALUES('roles',10);
INSERT INTO "sqlite_sequence" VALUES('users',10);
INSERT INTO "sqlite_sequence" VALUES('pickup_points',36);
INSERT INTO "sqlite_sequence" VALUES('units',30);
INSERT INTO "sqlite_sequence" VALUES('suppliers',30);
INSERT INTO "sqlite_sequence" VALUES('manufacturers',30);
INSERT INTO "sqlite_sequence" VALUES('categories',30);
INSERT INTO "sqlite_sequence" VALUES('products',30);
INSERT INTO "sqlite_sequence" VALUES('order_items',20);
COMMIT;
