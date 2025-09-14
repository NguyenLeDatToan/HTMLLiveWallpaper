// Cập nhật thời gian thực
function updateTime() {
    const now = new Date();
    
    // Định dạng thời gian
    let hours = now.getHours();
    const ampm = hours >= 12 ? 'PM' : 'AM';
    hours = hours % 12 || 12;
    const minutes = now.getMinutes().toString().padStart(2, '0');
    const seconds = now.getSeconds().toString().padStart(2, '0');
    
    // Cập nhật đồng hồ
    document.getElementById('time').textContent = `${hours}:${minutes}:${seconds} ${ampm}`;
    
    // Cập nhật ngày tháng
    const options = { 
        weekday: 'long', 
        year: 'numeric', 
        month: 'long', 
        day: 'numeric' 
    };
    document.getElementById('date').textContent = now.toLocaleDateString('vi-VN', options);
}

// Lấy thông tin thời tiết (giả lập)
function updateWeather() {
    // Trong thực tế, bạn có thể gọi API thời tiết ở đây
    const weatherData = {
        temp: Math.floor(Math.random() * 15) + 20, // Nhiệt độ ngẫu nhiên từ 20-35°C
        icon: ['☀️', '⛅', '🌧️', '⛈️', '🌤️'][Math.floor(Math.random() * 5)],
        location: 'Hà Nội, Việt Nam'
    };
    
    document.getElementById('temperature').textContent = `${weatherData.temp}°C`;
    document.getElementById('weather-icon').textContent = weatherData.icon;
    document.getElementById('location').textContent = weatherData.location;
}

// Khởi tạo
function init() {
    updateTime();
    updateWeather();
    createParticles();
    
    // Cập nhật thời gian mỗi giây
    setInterval(updateTime, 1000);
    
    // Cập nhật thời tiết mỗi 30 phút
    setInterval(updateWeather, 30 * 60 * 1000);
}

// Chạy khi tài liệu đã tải xong
document.addEventListener('DOMContentLoaded', init);
