/**
 * 网络连接检测工具
 * 检测设备是否连接到互联网
 */

class NetworkChecker {
    constructor() {
        this.isOnline = navigator.onLine;
        this.callbacks = [];
        this.checkInterval = null;
        
        // 监听浏览器在线/离线事件。
        // 注意：即使浏览器离线，手机本地的 Flask 服务仍可能可用，
        // 所以不直接采信 navigator.onLine，而是重新探测本地后端。
        window.addEventListener('online', () => {
            this.checkConnection().then(v => this.notifyCallbacks(v));
        });

        window.addEventListener('offline', () => {
            this.checkConnection().then(v => this.notifyCallbacks(v));
        });
        
        // 定期检测网络连接（每30秒）
        this.startPeriodicCheck();
    }
    
    /**
     * 检测「服务是否可用」状态
     *
     * 说明：本系统支持在手机本地（127.0.0.1）离线运行，因此这里**只探测本地后端**
     * （/api/user_count），不依赖任何外网资源。否则无网络时会白等数秒，
     * 表现为状态灯长时间显示「离线」，影响首屏观感与演示。
     *
     * @returns {Promise<boolean>} 本地服务是否可访问
     */
    async checkConnection() {
        const controller = new AbortController();
        const timer = setTimeout(() => controller.abort(), 1500);

        try {
            const response = await fetch('/api/user_count', {
                method: 'GET',
                cache: 'no-cache',
                signal: controller.signal
            });
            this.isOnline = response.ok;
            return this.isOnline;
        } catch (error) {
            // 本地服务不可达（服务未启动 / 已崩溃）
            this.isOnline = false;
            return false;
        } finally {
            clearTimeout(timer);
        }
    }
    
    /**
     * 注册状态变化回调
     * @param {Function} callback 回调函数
     */
    onStatusChange(callback) {
        if (typeof callback === 'function') {
            this.callbacks.push(callback);
        }
    }
    
    /**
     * 通知所有回调函数
     * @param {boolean} isOnline 是否在线
     */
    notifyCallbacks(isOnline) {
        this.callbacks.forEach(callback => {
            try {
                callback(isOnline);
            } catch (error) {
                console.error('网络状态回调错误:', error);
            }
        });
    }
    
    /**
     * 开始定期检测
     */
    startPeriodicCheck() {
        // 立即检测一次
        this.checkConnection();
        
        // 每30秒检测一次
        this.checkInterval = setInterval(() => {
            this.checkConnection().then(isOnline => {
                this.notifyCallbacks(isOnline);
            });
        }, 30000);
    }
    
    /**
     * 停止定期检测
     */
    stopPeriodicCheck() {
        if (this.checkInterval) {
            clearInterval(this.checkInterval);
            this.checkInterval = null;
        }
    }
    
    /**
     * 获取当前状态
     * @returns {boolean} 是否在线
     */
    getStatus() {
        return this.isOnline;
    }
}

// 创建全局实例
const networkChecker = new NetworkChecker();

// 导出供其他模块使用
if (typeof module !== 'undefined' && module.exports) {
    module.exports = NetworkChecker;
}

