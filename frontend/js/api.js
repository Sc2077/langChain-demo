/**
 * API 客户端
 * 封装所有 API 调用
 */

const API_BASE = '/api';

class APIClient {
    constructor() {
        this.token = localStorage.getItem('token');
    }
    
    setToken(token) {
        this.token = token;
        localStorage.setItem('token', token);
    }
    
    clearToken() {
        this.token = null;
        localStorage.removeItem('token');
    }
    
    getHeaders() {
        const headers = {
            'Content-Type': 'application/json'
        };
        if (this.token) {
            headers['Authorization'] = `Bearer ${this.token}`;
        }
        return headers;
    }
    
    async request(url, options = {}) {
        const config = {
            ...options,
            headers: {
                ...this.getHeaders(),
                ...options.headers
            }
        };
        
        try {
            const response = await fetch(url, config);
            const data = await response.json();
            
            if (!response.ok) {
                throw new Error(data.detail || '请求失败');
            }
            
            return data;
        } catch (error) {
            console.error('API Error:', error);
            throw error;
        }
    }
    
    // 认证相关
    async login(username, password) {
        return this.request(`${API_BASE}/auth/login`, {
            method: 'POST',
            body: JSON.stringify({ username, password })
        });
    }
    
    async logout() {
        this.clearToken();
        return Promise.resolve();
    }
    
    async getStatus() {
        return this.request(`${API_BASE}/auth/status`);
    }
    
    // 数据库相关
    async getSchema(dbType = 'sqlite', dbConfig = {}) {
        return this.request(`${API_BASE}/db/schema`, {
            method: 'POST',
            body: JSON.stringify({ db_type: dbType, db_config: dbConfig })
        });
    }
    
    async getTables(dbType = 'sqlite', dbConfig = {}) {
        return this.request(`${API_BASE}/db/tables`, {
            method: 'POST',
            body: JSON.stringify({ db_type: dbType, db_config: dbConfig })
        });
    }
    
    async testConnection(dbType = 'sqlite', dbConfig = {}) {
        return this.request(`${API_BASE}/db/connect`, {
            method: 'POST',
            body: JSON.stringify({ db_type: dbType, db_config: dbConfig })
        });
    }
    
    // 查询相关
    async naturalQuery(question, threadId = 'default', dbType = 'sqlite', dbConfig = {}, visualize = false) {
        return this.request(`${API_BASE}/query/natural`, {
            method: 'POST',
            body: JSON.stringify({
                question,
                thread_id: threadId,
                db_type: dbType,
                db_config: dbConfig,
                visualize
            })
        });
    }
    
    async getHistory(limit = 50) {
        return this.request(`${API_BASE}/query/history?limit=${limit}`);
    }
}

const api = new APIClient();