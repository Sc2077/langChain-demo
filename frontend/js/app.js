/**
 * 主应用逻辑
 */

document.addEventListener('DOMContentLoaded', function() {
    initApp();
});

async function initApp() {
    // 检查登录状态
    try {
        const status = await api.getStatus();
        showMainApp();
        loadUserInfo();
        initMainApp();
    } catch (error) {
        // 未登录，跳转到登录页面
        window.location.href = '/login';
    }
}

function showMainApp() {
    document.querySelector('.app-container').style.display = 'flex';
}

function loadUserInfo() {
    const username = localStorage.getItem('username') || '用户';
    document.getElementById('username-display').textContent = username;
}

function initMainApp() {
    initTabs();
    initQuery();
    initSchema();
    initSettings();
    initLogout();
}

// 标签页切换
function initTabs() {
    const navItems = document.querySelectorAll('.nav-item');
    navItems.forEach(item => {
        item.addEventListener('click', function(e) {
            e.preventDefault();
            
            // 移除所有激活状态
            navItems.forEach(nav => nav.classList.remove('active'));
            document.querySelectorAll('.tab-content').forEach(tab => {
                tab.classList.remove('active');
            });
            
            // 激活当前标签
            this.classList.add('active');
            const tabId = this.getAttribute('data-tab');
            document.getElementById(`${tabId}-tab`).classList.add('active');
        });
    });
}

// 查询功能
function initQuery() {
    const queryBtn = document.getElementById('queryBtn');
    const questionInput = document.getElementById('questionInput');
    
    queryBtn.addEventListener('click', async function() {
        const question = questionInput.value.trim();
        if (!question) {
            alert('请输入问题');
            return;
        }
        
        const dbType = document.getElementById('dbType').value;
        const visualize = document.getElementById('visualizeCheckbox').checked;
        const dbConfig = getDBConfig(dbType);
        
        // 显示加载状态
        setLoading(true);
        queryBtn.disabled = true;
        
        try {
            const result = await api.naturalQuery(
                question,
                'default',
                dbType,
                dbConfig,
                visualize
            );
            
            displayResult(result);
            addConversationItem(question, result);
            
            // 清空输入框
            questionInput.value = '';
            
        } catch (error) {
            alert(`查询失败: ${error.message}`);
        } finally {
            setLoading(false);
            queryBtn.disabled = false;
        }
    });
    
    // 回车键提交（Ctrl+Enter）
    questionInput.addEventListener('keydown', function(e) {
        if (e.ctrlKey && e.key === 'Enter') {
            queryBtn.click();
        }
    });
}

function displayResult(result) {
    const resultContainer = document.getElementById('queryResult');
    const answerContainer = document.getElementById('answerContainer');
    const sqlContainer = document.getElementById('sqlContainer');
    const chartContainer = document.getElementById('chartContainer');
    
    // 显示结果容器
    resultContainer.style.display = 'block';
    
    // 显示答案
    answerContainer.innerHTML = `
        <h3>答案</h3>
        <p>${escapeHtml(result.answer)}</p>
    `;
    
    // 显示 SQL（如果有）
    if (result.sql) {
        sqlContainer.innerHTML = `
            <h3>生成的 SQL</h3>
            <pre><code>${escapeHtml(result.sql)}</code></pre>
        `;
    } else {
        sqlContainer.innerHTML = '';
    }
    
    // 显示图表（如果有）
    if (result.chart_url) {
        chartContainer.innerHTML = `
            <h3>可视化图表</h3>
            <iframe src="${result.chart_url}" style="width: 100%; height: 500px; border: none;"></iframe>
        `;
    } else {
        chartContainer.innerHTML = '';
    }
}

function addConversationItem(question, result) {
    const history = document.getElementById('conversationHistory');
    const item = document.createElement('div');
    item.className = 'conversation-item';
    item.innerHTML = `
        <div class="conversation-question">
            <strong>您：</strong> ${escapeHtml(question)}
        </div>
        <div class="conversation-answer">
            <strong>系统：</strong> ${escapeHtml(result.answer)}
        </div>
    `;
    history.insertBefore(item, history.firstChild);
}

// Schema 功能
function initSchema() {
    const loadSchemaBtn = document.getElementById('loadSchemaBtn');
    const schemaDbType = document.getElementById('schemaDbType');
    
    loadSchemaBtn.addEventListener('click', async function() {
        const dbType = schemaDbType.value;
        const dbConfig = getDBConfig(dbType);
        
        setLoading(true);
        loadSchemaBtn.disabled = true;
        
        try {
            const result = await api.getSchema(dbType, dbConfig);
            document.getElementById('schemaContent').innerHTML = `
                <pre><code>${escapeHtml(result.schema)}</code></pre>
            `;
        } catch (error) {
            document.getElementById('schemaContent').innerHTML = `
                <p class="error">加载失败: ${error.message}</p>
            `;
        } finally {
            setLoading(false);
            loadSchemaBtn.disabled = false;
        }
    });
}

// 设置功能
function initSettings() {
    const settingsForm = document.getElementById('settingsForm');
    const testConnectionBtn = document.getElementById('testConnectionBtn');
    
    // 加载已保存的配置
    loadSettings();
    
    settingsForm.addEventListener('submit', function(e) {
        e.preventDefault();
        const config = getDBConfig('mysql');
        localStorage.setItem('mysqlConfig', JSON.stringify(config));
        alert('配置已保存');
    });
    
    testConnectionBtn.addEventListener('click', async function() {
        const config = getDBConfig('mysql');
        
        setLoading(true);
        testConnectionBtn.disabled = true;
        
        try {
            const result = await api.testConnection('mysql', config);
            if (result.success) {
                alert('连接成功！');
            } else {
                alert(`连接失败: ${result.message}`);
            }
        } catch (error) {
            alert(`连接测试失败: ${error.message}`);
        } finally {
            setLoading(false);
            testConnectionBtn.disabled = false;
        }
    });
}

function loadSettings() {
    const savedConfig = localStorage.getItem('mysqlConfig');
    if (savedConfig) {
        try {
            const config = JSON.parse(savedConfig);
            document.getElementById('mysqlHost').value = config.host || 'localhost';
            document.getElementById('mysqlPort').value = config.port || 3306;
            document.getElementById('mysqlUser').value = config.user || 'root';
            document.getElementById('mysqlPassword').value = config.password || '';
            document.getElementById('mysqlDatabase').value = config.database || 'chinook';
        } catch (e) {
            console.error('加载配置失败:', e);
        }
    }
}

function initLogout() {
    const logoutBtn = document.getElementById('logoutBtn');
    logoutBtn.addEventListener('click', async function() {
        if (confirm('确定要退出登录吗？')) {
            await api.logout();
            localStorage.removeItem('username');
            window.location.href = '/login';
        }
    });
}

// 工具函数
function getDBConfig(dbType) {
    if (dbType === 'mysql') {
        return {
            host: document.getElementById('mysqlHost').value,
            port: parseInt(document.getElementById('mysqlPort').value),
            user: document.getElementById('mysqlUser').value,
            password: document.getElementById('mysqlPassword').value,
            database: document.getElementById('mysqlDatabase').value
        };
    }
    return {};
}

function setLoading(loading) {
    const overlay = document.getElementById('loadingOverlay');
    if (overlay) {
        overlay.style.display = loading ? 'flex' : 'none';
    }
}

function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}