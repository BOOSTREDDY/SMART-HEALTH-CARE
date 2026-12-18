-- Run this file in MySQL:  mysql -u root -p < database.sql
CREATE DATABASE IF NOT EXISTS smart_healthcare;
USE smart_healthcare;

CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(120) NOT NULL UNIQUE,
    password VARCHAR(255) NOT NULL,
    city VARCHAR(80),
    role ENUM('patient','admin') DEFAULT 'patient',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS hospitals (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(150) NOT NULL,
    city VARCHAR(80) NOT NULL,
    address VARCHAR(255),
    phone VARCHAR(20),
    latitude DOUBLE,
    longitude DOUBLE,
    specialities VARCHAR(255) NOT NULL,   -- comma separated, e.g. "Cardiologist,Neurologist"
    beds INT DEFAULT 0,
    emergency TINYINT(1) DEFAULT 0,
    rating DECIMAL(2,1) DEFAULT 0.0
);

CREATE TABLE IF NOT EXISTS reviews (
    id INT AUTO_INCREMENT PRIMARY KEY,
    hospital_id INT NOT NULL,
    user_id INT NOT NULL,
    rating INT NOT NULL,
    comment VARCHAR(300),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (hospital_id) REFERENCES hospitals(id) ON DELETE CASCADE,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

-- SAMPLE DATA (fake names, only for testing - replace with real hospitals in the admin panel)
INSERT INTO hospitals (name, city, address, phone, latitude, longitude, specialities, beds, emergency, rating) VALUES
('Sample City Care Hospital','Hyderabad','Banjara Hills, Hyderabad','040-1111111',17.4126,78.4482,'General Physician,Cardiologist,Neurologist',250,1,4.5),
('Sample Green Valley Hospital','Hyderabad','Madhapur, Hyderabad','040-2222222',17.4483,78.3915,'General Physician,Dermatologist,Endocrinologist',120,1,4.2),
('Sample Lifeline Multispeciality','Hyderabad','Secunderabad, Hyderabad','040-3333333',17.4399,78.4983,'Cardiologist,Pulmonologist,Gastroenterologist,Orthopedic',400,1,4.7),
('Sample Sunrise Clinic','Hyderabad','Kukatpally, Hyderabad','040-4444444',17.4948,78.3996,'General Physician,Urologist,Dermatologist',60,0,3.9),
('Sample Apex Bone and Joint Centre','Hyderabad','Dilsukhnagar, Hyderabad','040-5555555',17.3688,78.5247,'Orthopedic,General Physician',90,0,4.0),
('Sample Metro Health Hospital','Vijayawada','Benz Circle, Vijayawada','0866-666666',16.5062,80.6480,'General Physician,Cardiologist,Pulmonologist,Neurologist',180,1,4.3);
