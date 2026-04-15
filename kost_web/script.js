// Constants
const ITEMS_PER_PAGE = 10;
const ITS_COORD = [-7.281970, 112.795323];

// State
let allKostData = [];
let filteredData = [];
let currentPage = 1;
let map;
let markersLayer;

// DOM Elements
const elements = {
    grid: document.getElementById('kostGrid'),
    mapContainer: document.getElementById('map'),
    searchInput: document.getElementById('searchInput'),
    minPrice: document.getElementById('minPrice'),
    maxPrice: document.getElementById('maxPrice'),
    sortSelect: document.getElementById('sortSelect'),
    resetBtn: document.getElementById('resetBtn'),
    resultCount: document.getElementById('resultCount'),
    dataLoading: document.getElementById('dataLoading'),
    mapLoading: document.getElementById('mapLoading'),
    emptyState: document.getElementById('emptyState'),
    prevBtn: document.getElementById('prevBtn'),
    nextBtn: document.getElementById('nextBtn'),
    pageNumbers: document.getElementById('pageNumbers')
};

// Format Rupiah
const formatRupiah = (numberStr) => {
    if (!numberStr) return "Hubungi Pemilik";
    // Extract numbers just in case it's a string like "Rp 1.000.000 / Bulan"
    const num = String(numberStr).replace(/[^0-9]/g, '');
    if (!num) return numberStr;
    return new Intl.NumberFormat('id-ID', { style: 'currency', currency: 'IDR', minimumFractionDigits: 0 }).format(num);
};

const extractNumber = (str) => {
    if(!str) return 0;
    const num = String(str).replace(/[^0-9]/g, '');
    return num ? parseInt(num, 10) : 0;
};

// Format WA Link
const getWaLink = (phoneStr) => {
    if (!phoneStr) return null;
    let clean = String(phoneStr).replace(/[^0-9]/g, '');
    if (clean.startsWith('0')) {
        clean = '62' + clean.substring(1);
    }
    return `https://wa.me/${clean}`;
};

// Initialize Map
const initMap = () => {
    map = L.map('map').setView(ITS_COORD, 13);
    
    L.tileLayer('https://{s}.basemaps.cartocdn.com/rastertiles/voyager/{z}/{x}/{y}{r}.png', {
        attribution: '&copy; OpenStreetMap contributors &copy; CARTO',
        subdomains: 'abcd',
        maxZoom: 20
    }).addTo(map);

    markersLayer = L.layerGroup().addTo(map);
    
    // Add Campus Markers
    const ucIcon = L.divIcon({ className: 'custom-icon', html: '<i class="ph-fill ph-student" style="color:#B91C1C; font-size:24px;"></i>' });
    L.marker([-7.281970, 112.795323], {icon: ucIcon}).addTo(map).bindPopup("<b>Institut Teknologi Sepuluh Nopember (ITS)</b>");
    L.marker([-7.268620, 112.784690], {icon: ucIcon}).addTo(map).bindPopup("<b>Universitas Airlangga (UNAIR)</b>");
    
    elements.mapLoading.classList.add('hidden');
};

// Update Map Markers
const updateMapMarkers = (data) => {
    markersLayer.clearLayers();
    
    const bounds = [];
    
    data.forEach(kost => {
        if (kost.Latitude && kost.Longitude) {
            const lat = parseFloat(kost.Latitude);
            const lng = parseFloat(kost.Longitude);
            
            if (isNaN(lat) || isNaN(lng)) return;
            
            bounds.push([lat, lng]);
            
            const waLink = getWaLink(kost['Nomor Telepon']);
            const harga = formatRupiah(kost.Harga);
            
            let popupContent = `
                <div style="min-width: 200px;">
                    <h3 style="margin:0 0 5px; font-family:'Outfit',sans-serif;">${kost['Nama Kost']}</h3>
                    <p style="margin:0 0 10px; color:#10B981; font-weight:bold;">${harga}</p>
                    <div style="display:flex; gap:8px;">
            `;
            
            if (waLink) {
                popupContent += `<a href="${waLink}" target="_blank" style="background:#25D366; color:white; padding:4px 8px; border-radius:4px; text-decoration:none; font-size:12px; font-weight:bold;">WhatsApp</a>`;
            }
            if (kost['Link Maps']) {
                popupContent += `<a href="${kost['Link Maps']}" target="_blank" style="background:#4F46E5; color:white; padding:4px 8px; border-radius:4px; text-decoration:none; font-size:12px; font-weight:bold;">Maps</a>`;
            }
            
            popupContent += `</div></div>`;
            
            const marker = L.marker([lat, lng]).bindPopup(popupContent);
            markersLayer.addLayer(marker);
        }
    });

    if(bounds.length > 0 && data.length <= 50) {
        // Only auto-fit if not too many markers to prevent zooming out too much
        map.fitBounds(bounds, {padding: [50, 50], maxZoom: 15});
    }
};

// Render Cards
const renderCards = () => {
    elements.grid.innerHTML = '';
    
    if (filteredData.length === 0) {
        elements.emptyState.classList.remove('hidden');
        elements.resultCount.textContent = '0';
        updateMapMarkers([]);
        return;
    }
    
    elements.emptyState.classList.add('hidden');
    elements.resultCount.textContent = filteredData.length;
    
    updateMapMarkers(filteredData); // Update map with all filtered items
    
    // Pagination slicing
    const startIndex = (currentPage - 1) * ITEMS_PER_PAGE;
    const endIndex = startIndex + ITEMS_PER_PAGE;
    const currentItems = filteredData.slice(startIndex, endIndex);
    
    currentItems.forEach(kost => {
        const waLink = getWaLink(kost['Nomor Telepon']);
        const hrgOriginal = extractNumber(kost.Harga);
        const hargaText = formatRupiah(kost.Harga);
        
        let murahBadge = '';
        if (hrgOriginal > 0 && hrgOriginal <= 1000000) {
            murahBadge = `<span class="murah-badge"><i class="ph-fill ph-tag"></i> Harga Pelajar</span>`;
        } else if (hrgOriginal > 0 && hrgOriginal > 1000000 && hrgOriginal <= 2000000) {
           // Standard 
        }

        const card = document.createElement('div');
        card.className = 'kost-card';
        card.innerHTML = `
            <div class="card-header">
                <h3 class="card-title">${kost['Nama Kost'] || 'Kost Tanpa Nama'}</h3>
                <div class="card-price">${hargaText} ${murahBadge}</div>
            </div>
            <div class="card-body">
                <div class="info-row">
                    <i class="ph-fill ph-map-pin"></i>
                    <span>${kost.Alamat || 'Alamat tidak tersedia'}</span>
                </div>
                ${kost['Nomor Telepon'] ? `
                <div class="info-row">
                    <i class="ph-fill ph-whatsapp-logo" style="color:#25D366"></i>
                    <span>${kost['Nomor Telepon']}</span>
                </div>` : ''}
                
                <div class="distance-tags">
                    ${kost['Jarak dari ITS'] ? `<span class="tag its"><i class="ph-fill ph-scooter"></i> ITS: ${kost['Jarak dari ITS']} km</span>` : ''}
                    ${kost['Jarak dari UNAIR'] ? `<span class="tag unair"><i class="ph-fill ph-scooter"></i> UNAIR: ${kost['Jarak dari UNAIR']} km</span>` : ''}
                </div>
            </div>
            <div class="card-footer">
                ${waLink ? `
                <a href="${waLink}" target="_blank" class="btn btn-whatsapp ${!kost['Link Maps'] ? 'btn-full' : ''}">
                    <i class="ph ph-whatsapp-logo"></i> Chat WhatsApp
                </a>` : ''}
                ${kost['Link Maps'] ? `
                <a href="${kost['Link Maps']}" target="_blank" class="btn btn-primary ${!waLink ? 'btn-full' : ''}">
                    <i class="ph ph-map-pin-line"></i> Buka Maps
                </a>` : ''}
            </div>
        `;
        elements.grid.appendChild(card);
    });
    
    renderPagination();
};

const renderPagination = () => {
    const totalPages = Math.ceil(filteredData.length / ITEMS_PER_PAGE);
    
    elements.prevBtn.disabled = currentPage === 1;
    elements.nextBtn.disabled = currentPage === totalPages || totalPages === 0;
    
    elements.pageNumbers.innerHTML = '';
    
    let startPage = Math.max(1, currentPage - 2);
    let endPage = Math.min(totalPages, startPage + 4);
    
    if (endPage - startPage < 4) {
        startPage = Math.max(1, endPage - 4);
    }
    
    for (let i = startPage; i <= endPage; i++) {
        const btn = document.createElement('button');
        btn.className = `page-btn ${i === currentPage ? 'active' : ''}`;
        btn.textContent = i;
        btn.onclick = () => {
            currentPage = i;
            renderCards();
            window.scrollTo({ top: elements.grid.offsetTop - 100, behavior: 'smooth' });
        };
        elements.pageNumbers.appendChild(btn);
    }
};

// Filter & Sort Logic
const applyFiltersAndSort = () => {
    const searchTerm = elements.searchInput.value.toLowerCase();
    const minP = parseInt(elements.minPrice.value) || 0;
    const maxP = parseInt(elements.maxPrice.value) || Infinity;
    const sortVal = elements.sortSelect.value;
    
    filteredData = allKostData.filter(kost => {
        // Search Match
        const matchName = String(kost['Nama Kost'] || '').toLowerCase().includes(searchTerm);
        const matchAddress = String(kost.Alamat || '').toLowerCase().includes(searchTerm);
        if (!matchName && !matchAddress) return false;
        
        // Price Match
        const priceNum = extractNumber(kost.Harga);
        // If it doesn't have price, we still show it unless strict limits are set
        if (priceNum > 0) {
            if (priceNum < minP || priceNum > maxP) return false;
        } else {
            // Keep items with hidden/unlisted prices only if no strict min filter applied
            if (minP > 0) return false; 
        }
        
        return true;
    });
    
    // Sort
    filteredData.sort((a, b) => {
        if (sortVal === 'price_asc') {
            const pa = extractNumber(a.Harga) || 999999999;
            const pb = extractNumber(b.Harga) || 999999999;
            return pa - pb;
        }
        if (sortVal === 'price_desc') {
            const pa = extractNumber(a.Harga) || 0;
            const pb = extractNumber(b.Harga) || 0;
            return pb - pa;
        }
        if (sortVal === 'dist_its') {
            const da = parseFloat(a['Jarak dari ITS']) || 999;
            const db = parseFloat(b['Jarak dari ITS']) || 999;
            return da - db;
        }
        if (sortVal === 'dist_unair') {
            const da = parseFloat(a['Jarak dari UNAIR']) || 999;
            const db = parseFloat(b['Jarak dari UNAIR']) || 999;
            return da - db;
        }
        return 0; // default
    });
    
    currentPage = 1;
    renderCards();
};

// Event Listeners setup
const setupEventListeners = () => {
    let debounceTimer;
    elements.searchInput.addEventListener('input', () => {
        clearTimeout(debounceTimer);
        debounceTimer = setTimeout(applyFiltersAndSort, 300);
    });
    
    elements.minPrice.addEventListener('input', applyFiltersAndSort);
    elements.maxPrice.addEventListener('input', applyFiltersAndSort);
    elements.sortSelect.addEventListener('change', applyFiltersAndSort);
    
    elements.resetBtn.addEventListener('click', () => {
        elements.searchInput.value = '';
        elements.minPrice.value = '';
        elements.maxPrice.value = '';
        elements.sortSelect.value = 'default';
        applyFiltersAndSort();
    });
    
    elements.prevBtn.addEventListener('click', () => {
        if (currentPage > 1) {
            currentPage--;
            renderCards();
        }
    });
    
    elements.nextBtn.addEventListener('click', () => {
        const totalPages = Math.ceil(filteredData.length / ITEMS_PER_PAGE);
        if (currentPage < totalPages) {
            currentPage++;
            renderCards();
        }
    });
};

// Load Data
const loadData = () => {
    Papa.parse('kost_data.csv', {
        download: true,
        header: true,
        skipEmptyLines: true,
        complete: function(results) {
            elements.dataLoading.classList.add('hidden');
            allKostData = results.data;
            filteredData = [...allKostData];
            renderCards();
        },
        error: function(err) {
            elements.dataLoading.innerHTML = `<i class="ph ph-warning-circle" style="color:red; font-size:2rem;"></i> <p style="color:black; margin-top:10px;">Gagal memuat kost_data.csv. Pastikan file berada di folder yang sama.</p>`;
            console.error("CSV Parse Error:", err);
        }
    });
};

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    initMap();
    setupEventListeners();
    loadData();
});
