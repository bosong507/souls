import * as THREE from 'three';
import { OrbitControls } from '../vendor/three/OrbitControls.js';

class NatureScene {
    constructor(container) {
        this.container = container;
        this.scene = new THREE.Scene();
        this.camera = new THREE.PerspectiveCamera(60, window.innerWidth / window.innerHeight, 0.1, 1000); // 视角改为60更具电影感
        this.renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
        this.controls = null;
        this.objects = [];
        this.time = 0; // 用于动画的时间变量
        
        this.init();
    }

    init() {
        // --- 1. 渲染器设置 ---
        this.renderer.setSize(window.innerWidth, window.innerHeight);
        this.renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2)); // 限制像素比以优化性能
        this.renderer.shadowMap.enabled = true; // 开启阴影
        this.renderer.shadowMap.type = THREE.PCFSoftShadowMap; // 柔和阴影
        // 天空颜色调整为更清新的蓝色
        const skyColor = 0x87CEEB;
        this.renderer.setClearColor(skyColor, 1);
        this.container.appendChild(this.renderer.domElement);

        // --- 2. 场景氛围（雾效） ---
        // 雾效是增加真实感和景深的关键
        this.scene.fog = new THREE.Fog(skyColor, 20, 90);

        // --- 3. 相机位置 ---
        this.camera.position.set(0, 15, 30);
        this.camera.lookAt(0, 0, 0);

        // --- 4. 灯光系统优化 ---
        // 环境光：稍微调亮一点，带一点冷色调
        const ambientLight = new THREE.AmbientLight(0xb0e0e6, 0.4); 
        this.scene.add(ambientLight);

        // 主光源（太阳）：暖色，投影
        const sunLight = new THREE.DirectionalLight(0xfff5e6, 1.2);
        sunLight.position.set(50, 80, 30);
        sunLight.castShadow = true;
        // 优化阴影范围和精度
        sunLight.shadow.mapSize.width = 2048;
        sunLight.shadow.mapSize.height = 2048;
        sunLight.shadow.camera.near = 0.5;
        sunLight.shadow.camera.far = 200;
        sunLight.shadow.camera.left = -50;
        sunLight.shadow.camera.right = 50;
        sunLight.shadow.camera.top = 50;
        sunLight.shadow.camera.bottom = -50;
        this.scene.add(sunLight);

        // 半球光：模拟天空反射光（天蓝）和地面反射光（草绿）
        const hemisphereLight = new THREE.HemisphereLight(0x87ceeb, 0x2e8b57, 0.4);
        this.scene.add(hemisphereLight);

        // --- 5. 控制器 ---
        this.controls = new OrbitControls(this.camera, this.renderer.domElement);
        this.controls.enableDamping = true;
        this.controls.dampingFactor = 0.05;
        this.controls.maxPolarAngle = Math.PI / 2 - 0.05; // 防止相机钻入地下
        this.controls.minDistance = 10;
        this.controls.maxDistance = 80;

        this.createNature();
        this.animate();

        window.addEventListener('resize', () => this.onWindowResize(), false);
    }

    // 辅助函数：生成 Low Poly 风格的材质
    createLowPolyMaterial(color) {
        return new THREE.MeshStandardMaterial({
            color: color,
            roughness: 0.8,
            metalness: 0.1,
            flatShading: true // 关键：开启平面着色，产生棱角分明的风格
        });
    }

    createNature() {
        this.createTerrain();
        this.createMountains();
        this.createTrees();
        this.createLake();
        this.createClouds();
    }

    createTerrain() {
        // 创建起伏的丘陵地面
        const geometry = new THREE.PlaneGeometry(120, 120, 40, 40);
        const posAttribute = geometry.attributes.position;
        
        // 使用正弦波叠加模拟自然地形，而不是完全随机
        for (let i = 0; i < posAttribute.count; i++) {
            const x = posAttribute.getX(i);
            const y = posAttribute.getY(i); // Plane 默认是 XY 平面，旋转后 Y 变成 Z
            
            // 叠加两个不同频率的波形，让地形更自然
            const z = Math.sin(x * 0.1) * 1.5 + Math.cos(y * 0.08) * 1.5 + Math.random() * 0.3;
            posAttribute.setZ(i, z);
        }
        
        geometry.computeVertexNormals();
        
        const material = this.createLowPolyMaterial(0x5ca904); // 更鲜艳的草绿色
        const ground = new THREE.Mesh(geometry, material);
        ground.rotation.x = -Math.PI / 2;
        ground.receiveShadow = true;
        this.scene.add(ground);
        this.objects.push(ground);
    }

    createMountains() {
        const mountainPositions = [
            { x: -25, z: -25, height: 25, radius: 12 },
            { x: 20, z: -30, height: 30, radius: 15 },
            { x: -15, z: -40, height: 20, radius: 10 },
            { x: 30, z: 10, height: 22, radius: 11 }, // 前景山
        ];

        mountainPositions.forEach(config => {
            // 使用 ConeGeometry 但减少分段数，配合 flatShading 制造硬朗风格
            const geometry = new THREE.ConeGeometry(config.radius, config.height, 7, 4); 
            const posAttribute = geometry.attributes.position;

            // 扰动顶点，让山体不规则
            for (let i = 0; i < posAttribute.count; i++) {
                const y = posAttribute.getY(i);
                if (y < 0) continue; // 不扰动底部
                
                const amp = 2.0; // 扰动幅度
                const x = posAttribute.getX(i) + (Math.random() - 0.5) * amp;
                const z = posAttribute.getZ(i) + (Math.random() - 0.5) * amp;
                posAttribute.setX(i, x);
                posAttribute.setZ(i, z);
            }
            geometry.computeVertexNormals();

            // 山体材质
            const material = this.createLowPolyMaterial(0x807663); // 灰褐色
            const mountain = new THREE.Mesh(geometry, material);
            mountain.position.set(config.x, config.height / 2 - 2, config.z); // 下沉一点掩盖接缝
            mountain.castShadow = true;
            mountain.receiveShadow = true;

            // 雪顶 (简单的白色部分，直接复用几何体稍微缩小上移不太行，这里用简单的材质混合思路)
            // 为了简单美观，我们再创建一个小的白色山顶套在上面
            const snowGeo = new THREE.ConeGeometry(config.radius * 0.45, config.height * 0.45, 7, 4);
             // 同样的扰动逻辑应用到雪顶（简化处理）
             const snowPos = snowGeo.attributes.position;
             for(let i=0; i<snowPos.count; i++) {
                 snowPos.setX(i, snowPos.getX(i) + (Math.random()-0.5));
                 snowPos.setZ(i, snowPos.getZ(i) + (Math.random()-0.5));
             }
            snowGeo.computeVertexNormals();
            
            const snowMat = this.createLowPolyMaterial(0xffffff);
            const snow = new THREE.Mesh(snowGeo, snowMat);
            // 放到山顶位置
            snow.position.y = config.height * 0.3; 
            mountain.add(snow);

            this.scene.add(mountain);
            this.objects.push(mountain);
        });
    }

    createTrees() {
        // 增加树木数量，并避免种在湖里
        for (let i = 0; i < 50; i++) {
            const angle = Math.random() * Math.PI * 2;
            const radius = 10 + Math.random() * 40; // 离中心一定距离
            const x = Math.cos(angle) * radius;
            const z = Math.sin(angle) * radius;

            // 简单的避让逻辑：如果在湖的范围内（假设湖在原点附近半径10），就不种
            if (x * x + z * z < 100) continue;

            this.createTree(x, z);
        }
    }

    createTree(x, z) {
        const group = new THREE.Group();
        
        // 树干：颜色更深
        const trunkGeo = new THREE.CylinderGeometry(0.3, 0.5, 2, 6);
        const trunkMat = this.createLowPolyMaterial(0x5c4033);
        const trunk = new THREE.Mesh(trunkGeo, trunkMat);
        trunk.castShadow = true;
        trunk.position.y = 1;
        group.add(trunk);

        // 树叶：三层结构，经典的 Low Poly 松树造型
        const leafColor = 0x2d5a27; // 深绿色
        const leafMat = this.createLowPolyMaterial(leafColor);

        const tiers = 3;
        for (let i = 0; i < tiers; i++) {
            // 越往上越小
            const size = 1 - i * 0.2;
            const yPos = 2 + i * 1.2;
            
            const coneGeo = new THREE.ConeGeometry(1.8 * size, 2.5, 6);
            const cone = new THREE.Mesh(coneGeo, leafMat);
            cone.position.y = yPos;
            cone.castShadow = true;
            cone.receiveShadow = true;
            
            // 给每层叶子一点随机旋转，增加自然感
            cone.rotation.y = Math.random() * Math.PI;
            group.add(cone);
        }
        
        // 根据地形调整高度（简单估算，直接设为0，依赖地形遮盖）
        // 如果要严谨贴合地形，需要计算该点的地形高度，这里简化处理，让树稍微埋一点下去
        group.position.set(x, -0.2, z); 
        
        // 整体随机缩放
        const s = 0.8 + Math.random() * 0.6;
        group.scale.set(s, s, s);

        group.userData.isWireframeTarget = true;
        this.scene.add(group);
        this.objects.push(group);
    }

    createLake() {
        // 不规则的湖面
        const geometry = new THREE.CircleGeometry(9, 16);
        const material = new THREE.MeshStandardMaterial({
            color: 0x4fc3f7,
            roughness: 0.1,
            metalness: 0.6, // 提高金属感模拟水面反射
            transparent: true,
            opacity: 0.85,
            flatShading: true
        });
        
        this.lake = new THREE.Mesh(geometry, material); // 保存引用以便动画
        this.lake.rotation.x = -Math.PI / 2;
        this.lake.position.set(0, 0.5, 0); // 稍微抬高一点点
        this.scene.add(this.lake);
        this.objects.push(this.lake);
    }

    createClouds() {
        for (let i = 0; i < 15; i++) {
            const cloudGroup = new THREE.Group();
            
            // 一个云朵由 3-5 个球体/方块组成
            const chunks = 3 + Math.floor(Math.random() * 3);
            const cloudMat = new THREE.MeshLambertMaterial({ 
                color: 0xffffff, 
                flatShading: true,
                transparent: true,
                opacity: 0.9
            });

            for(let j=0; j<chunks; j++) {
                // 使用 IcosahedronGeometry (二十面体) 更有风格
                const geo = new THREE.IcosahedronGeometry(Math.random() * 0.8 + 0.5, 0);
                const mesh = new THREE.Mesh(geo, cloudMat);
                mesh.position.set(
                    (Math.random() - 0.5) * 2,
                    (Math.random() - 0.5) * 1,
                    (Math.random() - 0.5) * 1.5
                );
                cloudGroup.add(mesh);
            }

            cloudGroup.position.set(
                (Math.random() - 0.5) * 80,
                15 + Math.random() * 10,
                (Math.random() - 0.5) * 60
            );
            
            cloudGroup.userData.speed = 0.02 + Math.random() * 0.03;
            
            this.scene.add(cloudGroup);
            this.objects.push(cloudGroup);
        }
    }

    animate() {
        requestAnimationFrame(() => this.animate());
        this.time += 0.01;

        if (this.controls) this.controls.update();

        // 简单的水面呼吸效果
        if (this.lake) {
            this.lake.scale.x = 1 + Math.sin(this.time) * 0.02;
            this.lake.scale.y = 1 + Math.cos(this.time) * 0.02;
        }

        // 云朵移动
        this.objects.forEach(obj => {
            if (obj.userData.speed) {
                obj.position.x += obj.userData.speed;
                if (obj.position.x > 50) {
                    obj.position.x = -50;
                }
            }
        });

        this.renderer.render(this.scene, this.camera);
    }

    onWindowResize() {
        this.camera.aspect = window.innerWidth / window.innerHeight;
        this.camera.updateProjectionMatrix();
        this.renderer.setSize(window.innerWidth, window.innerHeight);
    }
}

export default NatureScene;
