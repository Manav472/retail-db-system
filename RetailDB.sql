CREATE DATABASE RetailDB;
USE RetailDB;

-- Products Table
CREATE TABLE Products (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    price DECIMAL(10,2) NOT NULL,
    stock INT NOT NULL
);

-- Users Table
CREATE TABLE Users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    password VARCHAR(255) NOT NULL, -- keep plain for demo, hash later
    role ENUM('customer','employee') NOT NULL
);

-- Example users
INSERT INTO Users (username, password, role) VALUES
('admin', 'admin123', 'employee'),
('john', 'john123', 'customer');

-- Example products
INSERT INTO Products (name, price, stock) VALUES
('Laptop', 1200.00, 10),
('Smartphone', 700.00, 25),
('Headphones', 150.00, 50),
('Keyboard', 50.00, 30),
('Mouse', 25.00, 40);

SELECT * FROM Users;
SELECT * FROM Products;
SELECT * FROM Orders;

-- Orders table
CREATE TABLE Orders (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    order_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES Users(id)
);

-- Order items table (links products to orders)
CREATE TABLE OrderItems (
    id INT AUTO_INCREMENT PRIMARY KEY,
    order_id INT NOT NULL,
    product_id INT NOT NULL,
    quantity INT NOT NULL,
    FOREIGN KEY (order_id) REFERENCES Orders(id),
    FOREIGN KEY (product_id) REFERENCES Products(id)
);
