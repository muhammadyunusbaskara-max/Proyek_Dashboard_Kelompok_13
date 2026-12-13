# 1. Dataset penjualan digital utama untuk filter interaktif
Q1_BASE_SALES = """
SELECT 
    i.InvoiceId,
    i.InvoiceDate,
    YEAR(i.InvoiceDate) AS invoiceYear,
    DATE_FORMAT(i.InvoiceDate, '%Y-%m') AS invoiceMonth,
    i.BillingCountry,
    c.CustomerId,
    CONCAT(c.FirstName, ' ', c.LastName) AS customerName,
    t.TrackId,
    t.Name AS trackName,
    ROUND(t.Milliseconds / 60000.0, 2) AS durationMinutes,
    COALESCE(g.Name, 'Unknown') AS genreName,
    mt.Name AS mediaTypeName,
    COALESCE(al.Title, 'Single/Unknown') AS albumTitle,
    COALESCE(ar.Name, 'Unknown') AS artistName,
    il.UnitPrice,
    il.Quantity,
    (il.UnitPrice * il.Quantity) AS sales
FROM invoice i
JOIN invoiceline il ON i.InvoiceId = il.InvoiceId
JOIN customer c ON i.CustomerId = c.CustomerId
JOIN track t ON il.TrackId = t.TrackId
LEFT JOIN genre g ON t.GenreId = g.GenreId
JOIN mediatype mt ON t.MediaTypeId = mt.MediaTypeId
LEFT JOIN album al ON t.AlbumId = al.AlbumId
LEFT JOIN artist ar ON al.ArtistId = ar.ArtistId
WHERE i.InvoiceDate IS NOT NULL
"""

# 2. Ringkasan KPI pendapatan, jumlah transaksi, dan pelanggan
Q2_KPI_SUMMARY = """
SELECT 
    COUNT(DISTINCT i.InvoiceId) AS total_transaksi,
    COUNT(DISTINCT c.CustomerId) AS total_pelanggan,
    SUM(i.Total) AS total_pendapatan,
    AVG(i.Total) AS rata_rata_transaksi
FROM invoice i
JOIN customer c ON i.CustomerId = c.CustomerId
WHERE i.Total > 0
"""

# 3. Tren pendapatan dari waktu ke waktu per bulan
Q3_MONTHLY_TREND = """
SELECT 
    DATE_FORMAT(InvoiceDate, '%Y-%m') AS bulan,
    COUNT(InvoiceId) AS jumlah_transaksi,
    SUM(Total) AS total_pendapatan
FROM invoice
GROUP BY DATE_FORMAT(InvoiceDate, '%Y-%m')
ORDER BY bulan ASC
"""

# 4. Penjualan dan rata-rata durasi lagu per Genre
Q4_GENRE_SALES_DURATION = """
SELECT 
    g.Name AS genre,
    COUNT(DISTINCT t.TrackId) AS jumlah_lagu,
    ROUND(AVG(t.Milliseconds) / 60000.0, 2) AS rata_rata_durasi_menit,
    SUM(il.Quantity) AS trek_terjual,
    SUM(il.UnitPrice * il.Quantity) AS total_pendapatan
FROM genre g
JOIN track t ON g.GenreId = t.GenreId
JOIN invoiceline il ON t.TrackId = il.TrackId
GROUP BY g.GenreId, g.Name
HAVING SUM(il.Quantity) > 0
ORDER BY total_pendapatan DESC
"""

# 5. Top 10 artis dengan pendapatan tertinggi
Q5_TOP_ARTISTS = """
SELECT 
    ar.Name AS nama_artis,
    COUNT(DISTINCT al.AlbumId) AS jumlah_album,
    SUM(il.Quantity) AS trek_terjual,
    SUM(il.UnitPrice * il.Quantity) AS total_pendapatan
FROM artist ar
JOIN album al ON ar.ArtistId = al.ArtistId
JOIN track t ON al.AlbumId = t.AlbumId
JOIN invoiceline il ON t.TrackId = il.TrackId
GROUP BY ar.ArtistId, ar.Name
ORDER BY total_pendapatan DESC
LIMIT 10
"""

# 6. Top 10 album dengan pendapatan tertinggi
Q6_TOP_ALBUMS = """
SELECT 
    al.Title AS judul_album,
    ar.Name AS nama_artis,
    SUM(il.Quantity) AS trek_terjual,
    SUM(il.UnitPrice * il.Quantity) AS total_pendapatan
FROM album al
JOIN artist ar ON al.ArtistId = ar.ArtistId
JOIN track t ON al.AlbumId = t.AlbumId
JOIN invoiceline il ON t.TrackId = il.TrackId
GROUP BY al.AlbumId, al.Title, ar.Name
HAVING SUM(il.UnitPrice * il.Quantity) > 0
ORDER BY total_pendapatan DESC
LIMIT 10
"""

# 7. Pendapatan berdasarkan negara penagihan
Q7_COUNTRY_REVENUE = """
SELECT 
    i.BillingCountry AS negara,
    COUNT(DISTINCT c.CustomerId) AS jumlah_pelanggan,
    COUNT(DISTINCT i.InvoiceId) AS jumlah_transaksi,
    SUM(i.Total) AS total_pendapatan
FROM invoice i
JOIN customer c ON i.CustomerId = c.CustomerId
GROUP BY i.BillingCountry
HAVING SUM(i.Total) > 0
ORDER BY total_pendapatan DESC
"""

# 8. Top 10 pelanggan dengan pembelian terbesar
Q8_TOP_CUSTOMERS = """
SELECT 
    c.CustomerId AS id_pelanggan,
    CONCAT(c.FirstName, ' ', c.LastName) AS nama_pelanggan,
    c.Country AS negara,
    COUNT(i.InvoiceId) AS jumlah_transaksi,
    SUM(i.Total) AS total_pembelian,
    MAX(i.Total) AS transaksi_terbesar
FROM customer c
JOIN invoice i ON c.CustomerId = i.CustomerId
GROUP BY c.CustomerId, nama_pelanggan, c.Country
ORDER BY total_pembelian DESC
LIMIT 10
"""

# 9. Preferensi pelanggan berdasarkan jenis media
Q9_MEDIATYPE_PREFERENCE = """
SELECT 
    mt.Name AS jenis_media,
    COUNT(DISTINCT t.TrackId) AS jumlah_katalog,
    ROUND(AVG(t.Milliseconds) / 60000.0, 2) AS rata_rata_durasi_menit,
    SUM(il.Quantity) AS trek_terjual,
    SUM(il.UnitPrice * il.Quantity) AS total_pendapatan
FROM mediatype mt
JOIN track t ON mt.MediaTypeId = t.MediaTypeId
JOIN invoiceline il ON t.TrackId = il.TrackId
GROUP BY mt.MediaTypeId, mt.Name
ORDER BY total_pendapatan DESC
"""

# 10. Kinerja staf pendukung pelanggan (Support Representative)
Q10_SUPPORT_REP = """
SELECT 
    CONCAT(e.FirstName, ' ', e.LastName) AS nama_support_rep,
    COUNT(DISTINCT c.CustomerId) AS pelanggan_ditangani,
    COUNT(DISTINCT i.InvoiceId) AS jumlah_transaksi,
    SUM(i.Total) AS total_pendapatan
FROM employee e
JOIN customer c ON e.EmployeeId = c.SupportRepId
JOIN invoice i ON c.CustomerId = i.CustomerId
GROUP BY e.EmployeeId, nama_support_rep
ORDER BY total_pendapatan DESC
"""