import * as THREE from 'three';
import { OrbitControls } from '../vendor/three/OrbitControls.js';

class CityScene {
    constructor(container) {
        this.container = container;
        this.scene = new THREE.Scene();
        this.camera = new THREE.PerspectiveCamera(60, window.innerWidth / window.innerHeight, 0.1, 1000);
        this.renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
        this.controls = null;
        this.objects = [];
        this.cars = []; // 专门存储车流
        this.time = 0;
        
        this.init();
    }

    init() {
        // --- 1. 渲染器与环境 ---
        this.renderer.setSize(window.innerWidth, window.innerHeight);
        this.renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
        this.renderer.shadowMap.enabled = true;
        this.renderer.shadowMap.type = THREE.PCFSoftShadowMap;
        
        // 深色赛博朋克背景
        const fogColor = 0x050510;
        this.renderer.setClearColor(fogColor, 1);
        this.scene.fog = new THREE.FogExp2(fogColor, 0.02); // 指数雾，更有层次

        this.container.appendChild(this.renderer.domElement);

        // --- 2. 相机 ---
        this.camera.position.set(25, 15, 25);
        this.camera.lookAt(0, 0, 0);

        // --- 3. 灯光 ---
        // 整体环境蓝光
        const ambientLight = new THREE.AmbientLight(0x4040ff, 0.3);
        this.scene.add(ambientLight);

        // 模拟月光/城市辉光
        const dirLight = new THREE.DirectionalLight(0xaaccff, 0.8);
        dirLight.position.set(-20, 50, -20);
        dirLight.castShadow = true;
        dirLight.shadow.mapSize.width = 2048;
        dirLight.shadow.mapSize.height = 2048;
        this.scene.add(dirLight);

        // 霓虹点光源 (增加局部氛围)
        const pLight1 = new THREE.PointLight(0xff00ff, 1, 40); // 粉色
        pLight1.position.set(10, 10, 10);
        this.scene.add(pLight1);
        
        const pLight2 = new THREE.PointLight(0x00ffff, 1, 40); // 青色
        pLight2.position.set(-10, 15, -10);
        this.scene.add(pLight2);

        // --- 4. 控制器 ---
        this.controls = new OrbitControls(this.camera, this.renderer.domElement);
        this.controls.enableDamping = true;
        this.controls.autoRotate = true; // 自动缓慢旋转展示城市
        this.controls.autoRotateSpeed = 0.5;
        this.controls.maxPolarAngle = Math.PI / 2 - 0.05;

        this.createCity();
        this.animate();

        window.addEventListener('resize', () => this.onWindowResize(), false);
    }

    createCity() {
        // 1. 创建反光地面 (湿漉漉的柏油路感)
        const groundGeo = new THREE.PlaneGeometry(200, 200);
        const groundMat = new THREE.MeshStandardMaterial({ 
            color: 0x111111,
            roughness: 0.1,
            metalness: 0.8,
        });
        const ground = new THREE.Mesh(groundGeo, groundMat);
        ground.rotation.x = -Math.PI / 2;
        ground.receiveShadow = true;
        this.scene.add(ground);

        // 2. 创建网格线 (Grid Helper) 增加科技感
        const grid = new THREE.GridHelper(200, 100, 0xff00ff, 0x222222);
        grid.position.y = 0.01;
        this.scene.add(grid);

        // 3. 生成摩天大楼群
        this.createSkyscrapers();

        // 4. 创建车流光带
        this.createTraffic();
    }

    createSkyscrapers() {
        // 创建多个建筑群
        const geometryBox = new THREE.BoxGeometry(1, 1, 1);
        // 底部平移，使得缩放时从底部向上生长
        geometryBox.translate(0, 0.5, 0); 

        for (let i = 0; i < 60; i++) {
            // 随机分布，但避开中心十字路口
            let x = (Math.random() - 0.5) * 80;
            let z = (Math.random() - 0.5) * 80;
            if (Math.abs(x) < 4 && Math.abs(z) < 4) continue; // 留出中心空地

            this.createSingleBuilding(x, z);
        }
    }

    createSingleBuilding(x, z) {
        const height = Math.random() * 15 + 5;
        const width = Math.random() * 2 + 1.5;
        
        const group = new THREE.Group();
        group.position.set(x, 0, z);

        // 主体建筑颜色 (深色系)
        const color = new THREE.Color().setHSL(Math.random() * 0.1 + 0.6, 0.8, 0.1);
        const mat = new THREE.MeshStandardMaterial({
            color: color,
            roughness: 0.3,
            metalness: 0.6,
            flatShading: true
        });

        // 堆叠结构：像积木一样堆 2-3 层
        const layers = Math.floor(Math.random() * 3) + 1;
        let currentY = 0;
        let currentWidth = width;

        for (let j = 0; j < layers; j++) {
            const h = (height / layers) * (Math.random() * 0.5 + 0.8);
            const mesh = new THREE.Mesh(new THREE.BoxGeometry(currentWidth, h, currentWidth), mat);
            mesh.position.y = currentY + h / 2;
            mesh.castShadow = true;
            mesh.receiveShadow = true;
            group.add(mesh);
            
            // 添加发光窗户 (简单的随机点缀)
            this.addWindows(mesh, currentWidth, h);

            currentY += h;
            currentWidth *= 0.7; // 上一层变细
        }

        // 楼顶光柱/天线
        if (Math.random() > 0.5) {
            const lightGeo = new THREE.CylinderGeometry(0.1, 0.1, 1, 8);
            const lightMat = new THREE.MeshBasicMaterial({ color: 0xff00ff });
            const light = new THREE.Mesh(lightGeo, lightMat);
            light.position.y = currentY + 0.5;
            group.add(light);
        }

        this.scene.add(group);
        this.objects.push(group);
    }

    addWindows(parentMesh, width, height) {
        if (Math.random() > 0.7) return; // 有些楼是暗的

        // 简单的粒子或小方块作为窗户
        const winGeo = new THREE.PlaneGeometry(0.2, 0.2);
        const winMat = new THREE.MeshBasicMaterial({ color: 0xffffaa });
        const count = Math.floor(height * 2);
        
        for(let k=0; k<count; k++) {
            const win = new THREE.Mesh(winGeo, winMat);
            // 随机贴在表面
            const side = Math.floor(Math.random()*4);
            const offset = width/2 + 0.02;
            const y = (Math.random() - 0.5) * height;
            const shift = (Math.random() - 0.5) * width * 0.8;

            if(side===0) win.position.set(offset, y, shift); // +x
            else if(side===1) win.position.set(-offset, y, shift); // -x
            else if(side===2) win.position.set(shift, y, offset); // +z
            else if(side===3) win.position.set(shift, y, -offset); // -z
            
            if (side >= 2) win.rotation.y = Math.PI/2;
            
            // 坐标系转换
            win.position.add(parentMesh.position);
            parentMesh.parent.add(win); // 添加到 group
        }
    }

    createTraffic() {
        // 创建流动的光带
        const geometry = new THREE.BoxGeometry(1.5, 0.1, 0.1);
        
        // 红色尾灯
        const redMat = new THREE.MeshBasicMaterial({ color: 0xff0000 });
        // 白色头灯
        const whiteMat = new THREE.MeshBasicMaterial({ color: 0xaaccff });

        for (let i = 0; i < 40; i++) {
            const isRed = Math.random() > 0.5;
            const car = new THREE.Mesh(geometry, isRed ? redMat : whiteMat);
            
            // 随机分布在几条“主干道”上
            const lane = Math.floor(Math.random() * 4); 
            const offset = (Math.random() - 0.5) * 80;
            
            // 简单的十字路口逻辑
            if (Math.random() > 0.5) {
                // X 轴向
                car.position.set(offset, 0.3, lane * 5 - 7.5);
                car.userData.velocity = new THREE.Vector3(isRed ? 0.3 : -0.3, 0, 0);
                car.rotation.y = 0;
            } else {
                // Z 轴向
                car.position.set(lane * 5 - 7.5, 0.3, offset);
                car.userData.velocity = new THREE.Vector3(0, 0, isRed ? 0.3 : -0.3);
                car.rotation.y = Math.PI / 2;
            }
            
            // 随机长度模拟速度感
            car.scale.x = 1 + Math.random() * 3;

            this.scene.add(car);
            this.cars.push(car);
        }
    }

    animate() {
        requestAnimationFrame(() => this.animate());
        this.time += 0.01;

        if (this.controls) this.controls.update();

        // 车辆循环移动
        this.cars.forEach(car => {
            car.position.add(car.userData.velocity);
            
            const limit = 50;
            if (car.position.x > limit) car.position.x = -limit;
            if (car.position.x < -limit) car.position.x = limit;
            if (car.position.z > limit) car.position.z = -limit;
            if (car.position.z < -limit) car.position.z = limit;
        });

        this.renderer.render(this.scene, this.camera);
    }

    onWindowResize() {
        this.camera.aspect = window.innerWidth / window.innerHeight;
        this.camera.updateProjectionMatrix();
        this.renderer.setSize(window.innerWidth, window.innerHeight);
    }
}

export default CityScene;
