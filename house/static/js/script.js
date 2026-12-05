// 检查设备是否支持陀螺仪
if (window.DeviceOrientationEvent) {
    window.addEventListener('deviceorientation', handleOrientation);
}

// 处理设备方向变化
function handleOrientation(event) {
    const beta = event.beta;  // X轴旋转 (-180 到 180)
    const gamma = event.gamma; // Y轴旋转 (-90 到 90)

    // 获取需要添加摇摆效果的元素
    const mainContent = document.querySelector('.main-content');
    const header = document.querySelector('.header');
    const bottomNav = document.querySelector('.bottom-nav');
    const interactionButtons = document.querySelector('.interaction-buttons');

    // 限制倾斜角度在合理范围内
    const tiltX = Math.max(-15, Math.min(15, gamma)) / 2;
    const tiltY = Math.max(-15, Math.min(15, beta)) / 2;

    // 应用3D变换
    if (mainContent) {
        mainContent.style.transform = `rotateX(${-tiltY}deg) rotateY(${tiltX}deg)`;
    }

    if (header) {
        header.style.transform = `translateX(${tiltX}px) translateY(${tiltY}px)`;
    }

    if (bottomNav) {
        bottomNav.style.transform = `translateX(${-tiltX}px) translateY(${-tiltY}px)`;
    }

    if (interactionButtons) {
        interactionButtons.style.transform = `translateX(${-tiltX * 2}px) translateY(${-tiltY * 2}px)`;
    }
}

// 添加平滑过渡效果
document.addEventListener('DOMContentLoaded', () => {
    const elements = document.querySelectorAll('.main-content, .header, .bottom-nav, .interaction-buttons');
    elements.forEach(element => {
        element.classList.add('shake-element');
    });
}); 