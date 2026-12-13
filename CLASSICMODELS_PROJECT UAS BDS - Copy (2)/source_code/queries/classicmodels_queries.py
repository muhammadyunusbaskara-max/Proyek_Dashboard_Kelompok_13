# 1. Dataset transaksi utama untuk filter interaktif
Q1_BASE_SALES = """
SELECT 
    o.orderNumber,
    o.orderDate,
    o.requiredDate,
    o.shippedDate,
    YEAR(o.orderDate) AS orderYear,
    DATE_FORMAT(o.orderDate, '%Y-%m') AS orderMonth,
    o.status,
    CASE 
        WHEN o.shippedDate IS NULL THEN 'Belum Dikirim'
        WHEN o.shippedDate <= o.requiredDate THEN 'Tepat Waktu'
        ELSE 'Terlambat'
    END AS ketepatanKirim,
    c.customerNumber,
    c.customerName,
    c.country,
    p.productCode,
    p.productName,
    p.productLine,
    p.buyPrice,
    p.MSRP,
    (p.MSRP - p.buyPrice) AS unitMargin,
    od.quantityOrdered,
    od.priceEach,
    (od.quantityOrdered * od.priceEach) AS revenue,
    (od.quantityOrdered * (od.priceEach - p.buyPrice)) AS grossProfit,
    CONCAT(e.firstName, ' ', e.lastName) AS salesRepName,
    off.city AS officeCity
FROM orders o
JOIN orderdetails od ON o.orderNumber = od.orderNumber
JOIN products p ON od.productCode = p.productCode
JOIN customers c ON o.customerNumber = c.customerNumber
LEFT JOIN employees e ON c.salesRepEmployeeNumber = e.employeeNumber
LEFT JOIN offices off ON e.officeCode = off.officeCode
WHERE o.orderDate IS NOT NULL
"""

# 2. Ringkasan KPI penjualan & pelanggan
Q2_KPI_SUMMARY = """
SELECT 
    COUNT(DISTINCT o.orderNumber) AS total_pesanan,
    COUNT(DISTINCT o.customerNumber) AS total_pelanggan,
    SUM(od.quantityOrdered * od.priceEach) AS total_penjualan,
    AVG(od.quantityOrdered * od.priceEach) AS rata_rata_item
FROM orders o
JOIN orderdetails od ON o.orderNumber = od.orderNumber
WHERE o.status != 'Cancelled'
"""

# 3. Tren penjualan bulanan
Q3_MONTHLY_TREND = """
SELECT 
    DATE_FORMAT(o.orderDate, '%Y-%m') AS bulan,
    COUNT(DISTINCT o.orderNumber) AS jumlah_pesanan,
    SUM(od.quantityOrdered * od.priceEach) AS total_penjualan
FROM orders o
JOIN orderdetails od ON o.orderNumber = od.orderNumber
WHERE o.status != 'Cancelled'
GROUP BY DATE_FORMAT(o.orderDate, '%Y-%m')
ORDER BY bulan ASC
"""

# 4. Performa & margin keuntungan per Product Line
Q4_PRODUCTLINE_PROFIT = """
SELECT 
    pl.productLine AS lini_produk,
    COUNT(DISTINCT p.productCode) AS jumlah_produk,
    SUM(od.quantityOrdered) AS unit_terjual,
    SUM(od.quantityOrdered * od.priceEach) AS total_penjualan,
    AVG(p.MSRP - p.buyPrice) AS rata_rata_margin_katalog,
    SUM(od.quantityOrdered * (od.priceEach - p.buyPrice)) AS total_laba_kotor
FROM productlines pl
JOIN products p ON pl.productLine = p.productLine
JOIN orderdetails od ON p.productCode = od.productCode
GROUP BY pl.productLine
ORDER BY total_penjualan DESC
"""

# 5. Top 10 produk terlaris & margin keuntungannya
Q5_TOP_PRODUCTS_MARGIN = """
SELECT 
    p.productCode AS kode_produk,
    p.productName AS nama_produk,
    p.productLine AS lini_produk,
    (p.MSRP - p.buyPrice) AS margin_msrp,
    SUM(od.quantityOrdered) AS unit_terjual,
    SUM(od.quantityOrdered * od.priceEach) AS total_penjualan
FROM products p
JOIN orderdetails od ON p.productCode = od.productCode
GROUP BY p.productCode, p.productName, p.productLine, p.MSRP, p.buyPrice
HAVING SUM(od.quantityOrdered) > 0
ORDER BY total_penjualan DESC
LIMIT 10
"""

# 6. Kontribusi penjualan berdasarkan negara pelanggan
Q6_COUNTRY_SALES = """
SELECT 
    c.country AS negara,
    COUNT(DISTINCT c.customerNumber) AS jumlah_pelanggan,
    COUNT(DISTINCT o.orderNumber) AS jumlah_pesanan,
    SUM(od.quantityOrdered * od.priceEach) AS total_penjualan
FROM customers c
JOIN orders o ON c.customerNumber = o.customerNumber
JOIN orderdetails od ON o.orderNumber = od.orderNumber
GROUP BY c.country
HAVING SUM(od.quantityOrdered * od.priceEach) > 0
ORDER BY total_penjualan DESC
"""

# 7. Realisasi pembayaran per pelanggan
Q7_TOP_PAYMENTS = """
SELECT 
    c.customerNumber AS id_pelanggan,
    c.customerName AS nama_pelanggan,
    c.country AS negara,
    COUNT(pay.checkNumber) AS frekuensi_bayar,
    SUM(pay.amount) AS total_pembayaran,
    AVG(pay.amount) AS rata_rata_bayar,
    MAX(pay.amount) AS pembayaran_terbesar
FROM customers c
JOIN payments pay ON c.customerNumber = pay.customerNumber
GROUP BY c.customerNumber, c.customerName, c.country
HAVING SUM(pay.amount) > 0
ORDER BY total_pembayaran DESC
"""

# 8. Distribusi status pesanan & ketepatan waktu pengiriman
Q8_SHIPPING_PUNCTUALITY = """
SELECT 
    status AS status_pesanan,
    CASE 
        WHEN shippedDate IS NULL THEN 'Belum Dikirim'
        WHEN shippedDate <= requiredDate THEN 'Tepat Waktu'
        ELSE 'Terlambat'
    END AS ketepatan_pengiriman,
    COUNT(orderNumber) AS jumlah_pesanan,
    AVG(DATEDIFF(requiredDate, shippedDate)) AS rata_rata_selisih_hari
FROM orders
GROUP BY status, ketepatan_pengiriman
ORDER BY jumlah_pesanan DESC
"""

# 9. Kinerja sales representative pada tiap kantor cabang
Q9_SALES_REP_OFFICE = """
SELECT 
    CONCAT(e.firstName, ' ', e.lastName) AS nama_sales_rep,
    off.city AS kota_kantor,
    off.country AS negara_kantor,
    COUNT(DISTINCT c.customerNumber) AS jumlah_pelanggan,
    COUNT(DISTINCT o.orderNumber) AS jumlah_pesanan,
    SUM(od.quantityOrdered * od.priceEach) AS total_penjualan
FROM employees e
JOIN offices off ON e.officeCode = off.officeCode
JOIN customers c ON e.employeeNumber = c.salesRepEmployeeNumber
JOIN orders o ON c.customerNumber = o.customerNumber
JOIN orderdetails od ON o.orderNumber = od.orderNumber
GROUP BY e.employeeNumber, nama_sales_rep, off.city, off.country
ORDER BY total_penjualan DESC
"""

# 10. Tren realisasi pembayaran masuk per bulan
Q10_MONTHLY_PAYMENTS = """
SELECT 
    DATE_FORMAT(paymentDate, '%Y-%m') AS bulan_bayar,
    COUNT(checkNumber) AS jumlah_transaksi,
    SUM(amount) AS total_pembayaran,
    MIN(amount) AS bayar_minimum,
    MAX(amount) AS bayar_maksimum
FROM payments
WHERE paymentDate IS NOT NULL
GROUP BY DATE_FORMAT(paymentDate, '%Y-%m')
ORDER BY bulan_bayar ASC
"""