-- Ulduz sxemi: 2 ölçü (dimension) cədvəli + 1 fakt cədvəli
DROP TABLE IF EXISTS sales CASCADE;
DROP TABLE IF EXISTS products CASCADE;
DROP TABLE IF EXISTS cities CASCADE;

CREATE TABLE cities (
    city_id   SERIAL PRIMARY KEY,
    city_name VARCHAR(50) NOT NULL UNIQUE,
    region    VARCHAR(50) NOT NULL
);

CREATE TABLE products (
    product_id   INT PRIMARY KEY,
    product_name VARCHAR(100) NOT NULL,
    category     VARCHAR(50)  NOT NULL
);

CREATE TABLE sales (
    order_id        INT PRIMARY KEY,
    order_date      DATE          NOT NULL,
    city_id         INT           NOT NULL REFERENCES cities(city_id),
    product_id      INT           NOT NULL REFERENCES products(product_id),
    quantity        INT           NOT NULL CHECK (quantity > 0),
    unit_price      NUMERIC(10,2) NOT NULL CHECK (unit_price > 0),
    discount        NUMERIC(4,2)  NOT NULL DEFAULT 0 CHECK (discount BETWEEN 0 AND 1),
    total_amount    NUMERIC(12,2) NOT NULL,
    payment_method  VARCHAR(20)   NOT NULL,
    channel         VARCHAR(20)   NOT NULL,
    customer_age    SMALLINT,
    customer_gender CHAR(1),
    age_group       VARCHAR(10)
);

CREATE INDEX idx_sales_date     ON sales(order_date);
CREATE INDEX idx_sales_city     ON sales(city_id);
CREATE INDEX idx_sales_product  ON sales(product_id);
