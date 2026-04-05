/**
 * script.js - JavaScript principal do Curso de Redes de Computadores
 * Autor: Thaliandra Marques Gomes
 * Data: 2026
 */

// Aguarda o carregamento completo do DOM
document.addEventListener('DOMContentLoaded', function() {
    console.log('✅ Curso de Redes de Computadores iniciado!');
    
    // Inicializa todos os componentes
    initTooltips();
    initFormValidation();
    initAutoHideAlerts();
});

/**
 * Inicializa tooltips em elementos com data-tooltip
 */
function initTooltips() {
    const elementos = document.querySelectorAll('[data-tooltip]');
    
    elementos.forEach(el => {
        el.addEventListener('mouseenter', (e) => {
            const tooltip = document.createElement('div');
            tooltip.className = 'tooltip';
            tooltip.textContent = e.target.dataset.tooltip;
            
            document.body.appendChild(tooltip);
            
            const rect = e.target.getBoundingClientRect();
            tooltip.style.top = rect.top - tooltip.offsetHeight - 10 + 'px';
            tooltip.style.left = rect.left + (rect.width / 2) - (tooltip.offsetWidth / 2) + 'px';
            
            e.target._tooltip = tooltip;
        });
        
        el.addEventListener('mouseleave', (e) => {
            if (e.target._tooltip) {
                e.target._tooltip.remove();
                delete e.target._tooltip;
            }
        });
    });
}

/**
 * Inicializa validação de formulários
 */
function initFormValidation() {
    const forms = document.querySelectorAll('form');
    
    forms.forEach(form => {
        form.addEventListener('submit', (e) => {
            let isValid = true;
            
            // Valida campos obrigatórios
            const campos = form.querySelectorAll('[required]');
            campos.forEach(campo => {
                if (!campo.value.trim()) {
                    showFieldError(campo, 'Campo obrigatório');
                    isValid = false;
                } else {
                    clearFieldError(campo);
                }
                
                // Valida email
                if (campo.type === 'email' && campo.value) {
                    if (!isValidEmail(campo.value)) {
                        showFieldError(campo, 'Email inválido');
                        isValid = false;
                    }
                }
                
                // Valida senha
                if (campo.type === 'password' && campo.value && campo.id === 'senha') {
                    if (campo.value.length < 6) {
                        showFieldError(campo, 'A senha deve ter pelo menos 6 caracteres');
                        isValid = false;
                    }
                }
            });
            
            // Valida confirmação de senha
            const senha = form.querySelector('#senha');
            const confirmarSenha = form.querySelector('#confirmar_senha');
            
            if (senha && confirmarSenha && senha.value && confirmarSenha.value) {
                if (senha.value !== confirmarSenha.value) {
                    showFieldError(confirmarSenha, 'As senhas não coincidem');
                    isValid = false;
                }
            }
            
            if (!isValid) {
                e.preventDefault();
            }
        });
    });
}

/**
 * Valida formato de email
 */
function isValidEmail(email) {
    const re = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    return re.test(email);
}

/**
 * Mostra erro em campo do formulário
 */
function showFieldError(campo, mensagem) {
    clearFieldError(campo);
    
    campo.classList.add('error');
    
    const errorDiv = document.createElement('div');
    errorDiv.className = 'field-error';
    errorDiv.textContent = mensagem;
    
    campo.parentNode.appendChild(errorDiv);
}

/**
 * Limpa erro do campo
 */
function clearFieldError(campo) {
    campo.classList.remove('error');
    
    const errorDiv = campo.parentNode.querySelector('.field-error');
    if (errorDiv) {
        errorDiv.remove();
    }
}

/**
 * Auto-hide para alerts após 5 segundos
 */
function initAutoHideAlerts() {
    const alerts = document.querySelectorAll('.alert:not(.permanent)');
    
    alerts.forEach(alert => {
        setTimeout(() => {
            alert.style.transition = 'opacity 0.5s';
            alert.style.opacity = '0';
            
            setTimeout(() => {
                alert.remove();
            }, 500);
        }, 5000);
    });
}

/**
 * Formata data para o padrão brasileiro
 */
function formatDate(dateString) {
    const date = new Date(dateString);
    return date.toLocaleDateString('pt-BR', {
        day: '2-digit',
        month: '2-digit',
        year: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
    });
}

/**
 * Funções para confirmação de ações
 */
function confirmAction(message, callback) {
    if (confirm(message)) {
        callback();
    }
}

/**
 * Funções para scroll suave
 */
function smoothScroll(target) {
    const element = document.querySelector(target);
    if (element) {
        element.scrollIntoView({
            behavior: 'smooth',
            block: 'start'
        });
    }
}

/**
 * Função para copiar texto para área de transferência
 */
async function copyToClipboard(text) {
    try {
        await navigator.clipboard.writeText(text);
        showToast('Copiado para a área de transferência!', 'success');
    } catch (err) {
        showToast('Erro ao copiar', 'error');
    }
}

/**
 * Função para mostrar toast notifications
 */
function showToast(message, type = 'info') {
    // Remove toasts existentes
    const existingToast = document.querySelector('.toast');
    if (existingToast) {
        existingToast.remove();
    }
    
    // Cria novo toast
    const toast = document.createElement('div');
    toast.className = `toast toast-${type}`;
    toast.innerHTML = `
        <i class="fas ${getToastIcon(type)}"></i>
        <span>${message}</span>
    `;
    
    document.body.appendChild(toast);
    
    // Mostra com animação
    setTimeout(() => toast.classList.add('show'), 100);
    
    // Remove após 3 segundos
    setTimeout(() => {
        toast.classList.remove('show');
        setTimeout(() => toast.remove(), 300);
    }, 3000);
}

/**
 * Retorna ícone apropriado para o tipo de toast
 */
function getToastIcon(type) {
    const icons = {
        success: 'fa-check-circle',
        error: 'fa-exclamation-circle',
        warning: 'fa-exclamation-triangle',
        info: 'fa-info-circle'
    };
    return icons[type] || icons.info;
}

/**
 * Função para debounce (evitar múltiplas chamadas)
 */
function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

/**
 * Função para throttle (limitar taxa de chamadas)
 */
function throttle(func, limit) {
    let inThrottle;
    return function(...args) {
        if (!inThrottle) {
            func.apply(this, args);
            inThrottle = true;
            setTimeout(() => inThrottle = false, limit);
        }
    };
}

/**
 * Adiciona estilos CSS para tooltips e toasts
 */
(function addUtilityStyles() {
    const style = document.createElement('style');
    style.textContent = `
        /* Tooltips */
        [data-tooltip] {
            position: relative;
            cursor: help;
        }
        
        .tooltip {
            position: fixed;
            background: var(--dark-color);
            color: white;
            padding: 5px 10px;
            border-radius: 4px;
            font-size: 12px;
            z-index: 10000;
            pointer-events: none;
            animation: fadeIn 0.2s;
            white-space: nowrap;
        }
        
        .tooltip::after {
            content: '';
            position: absolute;
            bottom: -5px;
            left: 50%;
            transform: translateX(-50%);
            border-width: 5px 5px 0;
            border-style: solid;
            border-color: var(--dark-color) transparent transparent;
        }
        
        /* Field errors */
        .field-error {
            color: var(--danger-color);
            font-size: 12px;
            margin-top: 5px;
            animation: fadeIn 0.3s;
        }
        
        input.error {
            border-color: var(--danger-color) !important;
        }
        
        /* Toasts */
        .toast {
            position: fixed;
            bottom: 20px;
            right: 20px;
            background: white;
            padding: 15px 25px;
            border-radius: var(--border-radius);
            box-shadow: var(--shadow-lg);
            display: flex;
            align-items: center;
            gap: 10px;
            transform: translateX(400px);
            transition: transform 0.3s ease;
            z-index: 10001;
            max-width: 350px;
        }
        
        .toast.show {
            transform: translateX(0);
        }
        
        .toast-success {
            border-left: 4px solid var(--secondary-color);
        }
        
        .toast-success i {
            color: var(--secondary-color);
        }
        
        .toast-error {
            border-left: 4px solid var(--danger-color);
        }
        
        .toast-error i {
            color: var(--danger-color);
        }
        
        .toast-warning {
            border-left: 4px solid var(--warning-color);
        }
        
        .toast-warning i {
            color: var(--warning-color);
        }
        
        .toast-info {
            border-left: 4px solid var(--primary-color);
        }
        
        .toast-info i {
            color: var(--primary-color);
        }
        
        /* Loading spinner */
        .spinner {
            border: 3px solid #f3f3f3;
            border-top: 3px solid var(--primary-color);
            border-radius: 50%;
            width: 30px;
            height: 30px;
            animation: spin 1s linear infinite;
        }
        
        @keyframes spin {
            0% { transform: rotate(0deg); }
            100% { transform: rotate(360deg); }
        }
        
        /* Fade animations */
        @keyframes fadeIn {
            from {
                opacity: 0;
                transform: translateY(-10px);
            }
            to {
                opacity: 1;
                transform: translateY(0);
            }
        }
        
        @keyframes fadeOut {
            from {
                opacity: 1;
                transform: translateY(0);
            }
            to {
                opacity: 0;
                transform: translateY(-10px);
            }
        }
    `;
    
    document.head.appendChild(style);
})();
