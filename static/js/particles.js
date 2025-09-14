// Tạo hiệu ứng particles
function createParticles() {
    const colors = ['#ffffff', '#a8d8ea', '#aa96da', '#fcbad3', '#ffffd2'];
    const particlesContainer = document.createElement('div');
    particlesContainer.className = 'particles-container';
    document.body.appendChild(particlesContainer);
    
    // Tạo các particles
    for (let i = 0; i < 50; i++) {
        createParticle(particlesContainer, colors);
    }
    
    // Di chuyển particles
    moveParticles();
}

function createParticle(container, colors) {
    const particle = document.createElement('div');
    particle.className = 'particle';
    
    // Kích thước ngẫu nhiên từ 2px đến 6px
    const size = Math.random() * 4 + 2;
    
    // Vị trí ngẫu nhiên
    const posX = Math.random() * window.innerWidth;
    const posY = Math.random() * window.innerHeight;
    
    // Màu sắc ngẫu nhiên
    const color = colors[Math.floor(Math.random() * colors.length)];
    
    // Tốc độ di chuyển
    const speedX = (Math.random() - 0.5) * 0.5;
    const speedY = (Math.random() - 0.5) * 0.5;
    
    // Áp dụng các thuộc tính
    Object.assign(particle.style, {
        width: `${size}px`,
        height: `${size}px`,
        left: `${posX}px`,
        top: `${posY}px`,
        backgroundColor: color,
        '--speedX': speedX,
        '--speedY': speedY
    });
    
    container.appendChild(particle);
    return particle;
}

function moveParticles() {
    const particles = document.querySelectorAll('.particle');
    
    function animate() {
        particles.forEach(particle => {
            const speedX = parseFloat(particle.style.getPropertyValue('--speedX'));
            const speedY = parseFloat(particle.style.getPropertyValue('--speedY'));
            
            let x = parseFloat(particle.style.left) + speedX;
            let y = parseFloat(particle.style.top) + speedY;
            
            // Đổi hướng khi chạm biên
            if (x <= 0 || x >= window.innerWidth) {
                particle.style.setProperty('--speedX', -speedX);
            }
            
            if (y <= 0 || y >= window.innerHeight) {
                particle.style.setProperty('--speedY', -speedY);
            }
            
            // Cập nhật vị trí
            particle.style.left = `${x}px`;
            particle.style.top = `${y}px`;
        });
        
        requestAnimationFrame(animate);
    }
    
    animate();
}

// Thêm sự kiện resize để điều chỉnh particles khi thay đổi kích thước cửa sổ
window.addEventListener('resize', () => {
    const container = document.querySelector('.particles-container');
    if (container) {
        container.innerHTML = '';
        createParticles();
    }
});
