CREATE TABLE customers (
    customer_id SERIAL PRIMARY KEY,  
    name VARCHAR(100) NOT NULL,      
    email VARCHAR(100) UNIQUE NOT NULL CHECK (email ~* '^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$'),
    phone VARCHAR(20),               
    registration_date DATE NOT NULL DEFAULT CURRENT_DATE, 
    is_active BOOLEAN DEFAULT TRUE  
);

CREATE TABLE employees (
    employee_id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    position VARCHAR(50) NOT NULL,
    hire_date DATE NOT NULL,
    salary DECIMAL(10,2) CHECK (salary > 0),  
    email VARCHAR(100) UNIQUE NOT NULL
);

CREATE TABLE productcategories (
    category_id SERIAL PRIMARY KEY,
    name VARCHAR(50) NOT NULL UNIQUE,
    description TEXT,                
    parent_category_id INT,         
    is_active BOOLEAN DEFAULT TRUE,
    FOREIGN KEY (parent_category_id) REFERENCES productcategories(category_id) ON DELETE SET NULL ON UPDATE CASCADE
);

CREATE TABLE producttypes (
    type_id SERIAL PRIMARY KEY,
    name VARCHAR(50) NOT NULL UNIQUE,
    description TEXT,
    origin_country VARCHAR(50),
    harvest_year INT CHECK (harvest_year > 1900),
    is_organic BOOLEAN DEFAULT FALSE
);

CREATE TABLE products (
    product_id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    price DECIMAL(10,2) NOT NULL CHECK (price > 0),
    description TEXT,
    type_id INT NOT NULL,
    category_id INT NOT NULL,
    FOREIGN KEY (type_id) REFERENCES producttypes(type_id) ON DELETE RESTRICT ON UPDATE CASCADE,  
    FOREIGN KEY (category_id) REFERENCES productcategories(category_id) ON DELETE RESTRICT ON UPDATE CASCADE
);

CREATE TABLE supplies (
    supply_id SERIAL PRIMARY KEY,
    supplier_name VARCHAR(100) NOT NULL,
    supply_date DATE NOT NULL,
    product_id INT NOT NULL,
    quantity INT NOT NULL CHECK (quantity > 0),
    cost DECIMAL(10,2) NOT NULL,
    FOREIGN KEY (product_id) REFERENCES products(product_id) ON DELETE CASCADE ON UPDATE CASCADE  
);

CREATE TABLE inventory (
    inventory_id SERIAL PRIMARY KEY,
    product_id INT NOT NULL,
    quantity_available INT NOT NULL CHECK (quantity_available >= 0),
    last_update DATE NOT NULL DEFAULT CURRENT_DATE,
    location VARCHAR(50),
    min_stock_level INT DEFAULT 10,
    FOREIGN KEY (product_id) REFERENCES products(product_id) ON DELETE CASCADE ON UPDATE CASCADE 
);

CREATE TABLE orders (
    order_id SERIAL PRIMARY KEY,
    customer_id INT NOT NULL,
    order_date DATE NOT NULL DEFAULT CURRENT_DATE,
    total_amount DECIMAL(10,2) NOT NULL CHECK (total_amount >= 0),
    status VARCHAR(20) NOT NULL CHECK (status IN ('new', 'paid', 'shipped', 'cancelled')),
    employee_id INT, 
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id) ON DELETE CASCADE ON UPDATE CASCADE, 
    FOREIGN KEY (employee_id) REFERENCES employees(employee_id) ON DELETE SET NULL ON UPDATE CASCADE
);

CREATE TABLE orderitems (
    item_id SERIAL PRIMARY KEY,
    order_id INT NOT NULL,
    product_id INT NOT NULL,
    quantity INT NOT NULL CHECK (quantity > 0),
    price_per_unit DECIMAL(10,2) NOT NULL,
    subtotal DECIMAL(10,2) NOT NULL,
    FOREIGN KEY (order_id) REFERENCES orders(order_id) ON DELETE CASCADE ON UPDATE CASCADE,
    FOREIGN KEY (product_id) REFERENCES products(product_id) ON DELETE RESTRICT ON UPDATE CASCADE
);

CREATE TABLE reviews (
    review_id SERIAL PRIMARY KEY,
    product_id INT NOT NULL,
    customer_id INT NOT NULL,
    rating INT NOT NULL CHECK (rating BETWEEN 1 AND 5),
    comment TEXT,
    review_date DATE NOT NULL DEFAULT CURRENT_DATE,
    is_complaint BOOLEAN DEFAULT FALSE, 
    FOREIGN KEY (product_id) REFERENCES products(product_id) ON DELETE CASCADE ON UPDATE CASCADE,  
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id) ON DELETE CASCADE ON UPDATE CASCADE
);

CREATE TABLE auditlog (
    log_id SERIAL PRIMARY KEY,
    table_name VARCHAR(50) NOT NULL,
    operation VARCHAR(10) NOT NULL, 
    row_id INT NOT NULL,
    old_data JSONB,  
    new_data JSONB,
    changed_by INT, 
    change_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);




CREATE OR REPLACE FUNCTION audit_orders() RETURNS TRIGGER AS $$
BEGIN
    IF (TG_OP = 'INSERT') THEN
        INSERT INTO auditlog (table_name, operation, row_id, new_data, changed_by)
        VALUES ('Orders', 'INSERT', NEW.order_id, row_to_json(NEW), NEW.customer_id);
    ELSIF (TG_OP = 'UPDATE') THEN
        INSERT INTO auditlog (table_name, operation, row_id, old_data, new_data, changed_by)
        VALUES ('Orders', 'UPDATE', NEW.order_id, row_to_json(OLD), row_to_json(NEW), NEW.customer_id);
    ELSIF (TG_OP = 'DELETE') THEN
        INSERT INTO auditlog (table_name, operation, row_id, old_data, changed_by)
        VALUES ('Orders', 'DELETE', OLD.order_id, row_to_json(OLD), OLD.customer_id);
    END IF;
    RETURN NULL;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trig_audit_orders
AFTER INSERT OR UPDATE OR DELETE ON orders
FOR EACH ROW EXECUTE FUNCTION audit_orders();

CREATE OR REPLACE FUNCTION audit_products() RETURNS TRIGGER AS $$
BEGIN
    IF (TG_OP = 'INSERT') THEN
        INSERT INTO auditlog (table_name, operation, row_id, new_data)
        VALUES ('Products', 'INSERT', NEW.product_id, row_to_json(NEW));
    ELSIF (TG_OP = 'UPDATE') THEN
        INSERT INTO auditlog (table_name, operation, row_id, old_data, new_data)
        VALUES ('Products', 'UPDATE', NEW.product_id, row_to_json(OLD), row_to_json(NEW));
        UPDATE inventory SET last_update = CURRENT_DATE WHERE product_id = NEW.product_id;
    ELSIF (TG_OP = 'DELETE') THEN
        INSERT INTO auditlog (table_name, operation, row_id, old_data)
        VALUES ('Products', 'DELETE', OLD.product_id, row_to_json(OLD));
    END IF;
    RETURN NULL;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trig_audit_products
AFTER INSERT OR UPDATE OR DELETE ON products
FOR EACH ROW EXECUTE FUNCTION audit_products();

CREATE OR REPLACE FUNCTION calculate_order_total(order_id INT) RETURNS DECIMAL AS $$
DECLARE
    total DECIMAL(10,2);
BEGIN
    SELECT SUM(subtotal) INTO total FROM orderitems WHERE orderitems.order_id = calculate_order_total.order_id;
    RETURN total;
END;
$$ LANGUAGE plpgsql;

CREATE OR REPLACE FUNCTION sales_report() RETURNS TABLE (product_name VARCHAR, total_sold BIGINT, revenue DECIMAL) AS $$
BEGIN
    RETURN QUERY
    SELECT p.name, SUM(oi.quantity) AS total_sold, SUM(oi.subtotal) AS revenue
    FROM products p
    JOIN orderitems oi ON p.product_id = oi.product_id
    GROUP BY p.name
    ORDER BY revenue DESC;
END;
$$ LANGUAGE plpgsql;

CREATE VIEW salesbycustomer AS
SELECT c.name AS customer_name, COUNT(o.order_id) AS order_count, SUM(o.total_amount) AS total_spent
FROM customers c
JOIN orders o ON c.customer_id = o.customer_id
GROUP BY c.name;

CREATE VIEW inventorystatus AS
SELECT p.name AS product_name, i.quantity_available, 
       CASE WHEN i.quantity_available < i.min_stock_level THEN 'Low Stock' ELSE 'OK' END AS status
FROM products p
JOIN inventory i ON p.product_id = i.product_id;

CREATE VIEW productratings AS
SELECT p.name AS product_name, AVG(r.rating) AS average_rating, COUNT(r.review_id) AS review_count
FROM products p
JOIN reviews r ON p.product_id = r.product_id
GROUP BY p.name;

CREATE INDEX IF NOT EXISTS idx_products_category ON products(category_id);

CREATE INDEX IF NOT EXISTS idx_orders_customer ON orders(customer_id);

CREATE INDEX IF NOT EXISTS idx_orderitems_product ON orderitems(product_id);

CREATE INDEX IF NOT EXISTS idx_reviews_product ON reviews(product_id);

EXPLAIN (ANALYZE) SELECT * FROM products 
WHERE category_id = 3;

EXPLAIN (ANALYZE) SELECT * FROM orders 
WHERE customer_id = 50 
ORDER BY order_date DESC;

EXPLAIN (ANALYZE) SELECT p.name, SUM(oi.quantity) as total_sold
FROM products p
JOIN orderitems oi ON p.product_id = oi.product_id
GROUP BY p.name
ORDER BY total_sold DESC
LIMIT 10;

EXPLAIN (ANALYZE) 
SELECT rating, comment FROM reviews WHERE product_id = 100;