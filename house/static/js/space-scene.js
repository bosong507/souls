import * as THREE from 'three';
import { OrbitControls } from '../vendor/three/OrbitControls.js';

class SpaceScene {
    constructor(container) {
        this.container = container;
        this.scene = new THREE.Scene();
        this.camera = new THREE.PerspectiveCamera(60, window.innerWidth / window.innerHeight, 0.1, 1000);
        this.renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
        this.controls = null;
        this.objects = []; // 存一般物体
        this.asteroids = []; // 专门存小行星以便优化动画
        
        this.init();
    }

    init() {
        // --- 1. 渲染器 ---
        this.renderer.setSize(window.innerWidth, window.innerHeight);
        this.renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
        this.renderer.setClearColor(0x000000, 1);
        // 开启阴影
        this.renderer.shadowMap.enabled = true;
        this.renderer.shadowMap.type = THREE.PCFSoftShadowMap;
        this.container.appendChild(this.renderer.domElement);

        // --- 2. 相机 ---
        this.camera.position.set(20, 10, 25);
        this.camera.lookAt(0, 0, 0);

        // --- 3. 灯光 (高对比度太空光) ---
        // 太阳光 (强烈的暖白光)
        const sunLight = new THREE.PointLight(0xffeedd, 1.5, 300);
        sunLight.position.set(50, 20, 50);
        sunLight.castShadow = true;
        sunLight.shadow.mapSize.width = 1024;
        sunLight.shadow.mapSize.height = 1024;
        this.scene.add(sunLight);

        // 太阳本体 (仅仅是个发光球，不参与光照计算)
        const sunGeo = new THREE.SphereGeometry(2, 32, 32);
        const sunMat = new THREE.MeshBasicMaterial({ color: 0xffffee });
        const sunMesh = new THREE.Mesh(sunGeo, sunMat);
        sunMesh.position.copy(sunLight.position);
        this.scene.add(sunMesh);

        // 微弱的环境光 (模拟星光反射)
        const ambientLight = new THREE.AmbientLight(0x222233, 0.15);
        this.scene.add(ambientLight);

        // --- 4. 控制器 ---
        this.controls = new OrbitControls(this.camera, this.renderer.domElement);
        this.controls.enableDamping = true;
        this.controls.dampingFactor = 0.05;
        this.controls.minDistance = 10;
        this.controls.maxDistance = 100;

        this.createSpace();
        this.animate();

        window.addEventListener('resize', () => this.onWindowResize(), false);
    }

    createSpace() {
        this.createStarField();
        this.createPlanet();
        this.createAsteroidBelt();
        this.createSpaceStation();
    }

    createStarField() {
        // 创建两层星空：一层亮且少，一层暗且多，制造景深
        const createStars = (count, size, range) => {
            const geo = new THREE.BufferGeometry();
            const pos = new Float32Array(count * 3);
            for(let i=0; i<count*3; i++) {
                pos[i] = (Math.random() - 0.5) * range;
            }
            geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
            const mat = new THREE.PointsMaterial({
                size: size,
                color: 0xffffff,
                transparent: true,
                opacity: 0.8
            });
            const points = new THREE.Points(geo, mat);
            this.scene.add(points);
        };

        createStars(2000, 0.15, 400); // 远景微尘
        createStars(300, 0.4, 400);   // 近景亮星
    }

    createPlanet() {
        const group = new THREE.Group();

        // 1. 星球地表 (Low Poly 风格)
        // 使用 IcosahedronGeometry 并细分 4 次，细节丰富
        const planetGeo = new THREE.IcosahedronGeometry(6, 3);
        
        // 顶点着色逻辑：根据顶点的高度给颜色 (模拟海洋和陆地)
        const pos = planetGeo.attributes.position;
        const colors = [];
        const colorSea = new THREE.Color(0x1a237e); // 深海蓝
        const colorLand = new THREE.Color(0x4caf50); // 陆地绿
        const colorIce = new THREE.Color(0xffffff); // 极地白

        // 添加顶点噪波让星球表面不平整
        for (let i = 0; i < pos.count; i++) {
            const v = new THREE.Vector3(pos.getX(i), pos.getY(i), pos.getZ(i));
            // 简单的噪波模拟
            const noise = Math.sin(v.x * 2) * Math.sin(v.y * 2) * Math.sin(v.z * 2);
            const height = 1 + noise * 0.05;
            
            v.multiplyScalar(height);
            pos.setXYZ(i, v.x, v.y, v.z);

            // 简单的基于高度的着色
            let c = colorSea.clone();
            if (noise > 0.1) c = colorLand.clone();
            if (Math.abs(v.y) > 4.5) c = colorIce.clone();
            
            colors.push(c.r, c.g, c.b);
        }
        
        planetGeo.setAttribute('color', new THREE.Float32BufferAttribute(colors, 3));
        planetGeo.computeVertexNormals();

        const planetMat = new THREE.MeshStandardMaterial({
            vertexColors: true,
            roughness: 0.8,
            metalness: 0.1,
            flatShading: true // 关键：开启面着色
        });
        
        const planet = new THREE.Mesh(planetGeo, planetMat);
        planet.receiveShadow = true;
        planet.castShadow = true;
        group.add(planet);

        // 2. 大气层辉光 (稍微大一点的透明球体)
        const atmoGeo = new THREE.SphereGeometry(7, 64, 64);
        const atmoMat = new THREE.MeshPhongMaterial({
            color: 0x44aaff,
            transparent: true,
            opacity: 0.15,
            side: THREE.BackSide, // 渲染背面
            blending: THREE.AdditiveBlending // 叠加混合模式发光
        });
        const atmo = new THREE.Mesh(atmoGeo, atmoMat);
        group.add(atmo);

        group.userData.rotationSpeed = 0.001;
        this.planetGroup = group; // 保存引用以便旋转
        this.scene.add(group);
    }

    createAsteroidBelt() {
        // 创建小行星带
        const count = 150;
        // 使用 Dodecahedron (十二面体) 作为小行星基础形状，很有岩石感
        const geo = new THREE.DodecahedronGeometry(0.5, 0); 
        const mat = new THREE.MeshStandardMaterial({
            color: 0x888888,
            roughness: 0.9,
            flatShading: true
        });

        for (let i = 0; i < count; i++) {
            const asteroid = new THREE.Mesh(geo, mat);
            
            // 环形分布逻辑
            const angle = Math.random() * Math.PI * 2;
            const distance = 12 + Math.random() * 6; // 距离星球 12-18 单位
            const spreadY = (Math.random() - 0.5) * 2; // 上下轻微浮动

            asteroid.position.set(
                Math.cos(angle) * distance,
                spreadY,
                Math.sin(angle) * distance
            );
            
            // 随机大小和旋转
            const s = Math.random() * 0.8 + 0.2;
            asteroid.scale.set(s, s, s);
            asteroid.rotation.set(Math.random()*Math.PI, Math.random()*Math.PI, 0);

            // 保存轨道数据
            asteroid.userData = {
                distance: distance,
                angle: angle,
                speed: (Math.random() * 0.002 + 0.001) * (Math.random() > 0.5 ? 1 : 1), // 统一方向更好看
                rotSpeed: Math.random() * 0.02
            };
            
            asteroid.castShadow = true;
            asteroid.receiveShadow = true;
            this.scene.add(asteroid);
            this.asteroids.push(asteroid);
        }
    }

    createSpaceStation() {
        const group = new THREE.Group();

        // 使用更简洁的组合形状
        const matSilver = new THREE.MeshStandardMaterial({ color: 0xdddddd, roughness: 0.3, metalness: 0.8 });
        const matSolar = new THREE.MeshStandardMaterial({ color: 0x1122aa, roughness: 0.2, metalness: 0.5 });

        // 核心舱
        const core = new THREE.Mesh(new THREE.CylinderGeometry(0.5, 0.5, 4, 8), matSilver);
        core.rotation.z = Math.PI / 2;
        group.add(core);

        // 环形居住区
        const ring = new THREE.Mesh(new THREE.TorusGeometry(1.5, 0.2, 8, 16), matSilver);
        ring.rotation.y = Math.PI / 2;
        group.add(ring);

        // 太阳能板 (两片大板子)
        const panelGeo = new THREE.BoxGeometry(1, 3, 0.05);
        const leftPanel = new THREE.Mesh(panelGeo, matSolar);
        leftPanel.position.x = -2.5;
        group.add(leftPanel);

        const rightPanel = new THREE.Mesh(panelGeo, matSolar);
        rightPanel.position.x = 2.5;
        group.add(rightPanel);

        // 放在星球轨道外
        group.position.set(8, 5, 8);
        
        // 稍微倾斜，增加动感
        group.rotation.set(0.5, 0.5, 0);

        this.scene.add(group);
        this.objects.push(group);
    }

    animate() {
        requestAnimationFrame(() => this.animate());

        if (this.controls) this.controls.update();

        // 1. 星球自转
        if (this.planetGroup) {
            this.planetGroup.rotation.y += 0.001;
        }

        // 2. 小行星带公转
        this.asteroids.forEach(obj => {
            const d = obj.userData;
            d.angle += d.speed;
            
            obj.position.x = Math.cos(d.angle) * d.distance;
            obj.position.z = Math.sin(d.angle) * d.distance;
            
            obj.rotation.x += d.rotSpeed;
            obj.rotation.y += d.rotSpeed;
        });

        // 3. 空间站漂浮
        this.objects.forEach(obj => {
            obj.rotation.y += 0.005;
            // 简单的上下浮动
            obj.position.y += Math.sin(Date.now() * 0.001) * 0.005;
        });

        this.renderer.render(this.scene, this.camera);
    }

    onWindowResize() {
        this.camera.aspect = window.innerWidth / window.innerHeight;
        this.camera.updateProjectionMatrix();
        this.renderer.setSize(window.innerWidth, window.innerHeight);
    }
}

export default SpaceScene;
