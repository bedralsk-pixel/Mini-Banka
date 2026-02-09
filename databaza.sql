Create DATABASE mini_banka;
USE mini_banka;

CREATE TABLE ucty (
 id INT AUTO_INCREMENT PRIMARY KEY,
 prve_meno VARCHAR(50),
 druhe_meno VARCHAR(50),
 heslo VARCHAR(50),
 cislo_uctu VARCHAR(20),
 balance DECIMAL(10,2)
);

CREATE TABLE transakcie (
    id_transakcie INT AUTO_INCREMENT PRIMARY KEY,
    id_pouzivateľa INT, 
    typ ENUM('vklad', 'vyber', 'prevod'), 
    suma DECIMAL(10, 2),
    datum_cas TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (id_pouzivateľa) REFERENCES ucty(id) ON DELETE CASCADE
);