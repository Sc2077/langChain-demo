/**
 * 登录页面逻辑
 */

document.addEventListener('DOMContentLoaded', function() {
    initLogin();
});

function initLogin() {
    const loginForm = document.getElementById('loginForm');
    
    loginForm.addEventListener('submit', async function(e) {
        e.preventDefault();
        
        const username = document.getElementById('username').value.trim();
        const password = document.getElementById('password').value;
        const errorEl = document.getElementById('error-message');
        const submitBtn = loginForm.querySelector('button[type="submit"]');
        
        // 清除错误消息
        errorEl.textContent = '';
        
        // 验证输入
        if (!username || !password) {
            errorEl.textContent = '请输入用户名和密码';
            return;
        }
        
        // 显示加载状态
        submitBtn.disabled = true;
        submitBtn.querySelector('.btn-text').style.display = 'none';
        submitBtn.querySelector('.btn-loading').style.display = 'inline';
        
        try {
            // 调用登录 API
            const result = await api.login(username, password);
            
            // 保存 token
            api.setToken(result.access_token);
            
            // 跳转到主页面
            window.location.href = '/app';
            
        } catch (error) {
            errorEl.textContent = error.message || '登录失败，请检查用户名和密码';
            submitBtn.disabled = false;
            submitBtn.querySelector('.btn-text').style.display = 'inline';
            submitBtn.querySelector('.btn-loading').style.display = 'none';
        }
    });
    
    // 回车键提交
    loginForm.addEventListener('keypress', function(e) {
        if (e.key === 'Enter') {
            loginForm.dispatchEvent(new Event('submit'));
        }
    });
    
    // 自动聚焦到用户名输入框
    document.getElementById('username').focus();
}