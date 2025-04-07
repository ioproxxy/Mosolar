/**
 * MoSolar Technologies - Main JavaScript
 */
document.addEventListener('DOMContentLoaded', function() {
    // Initialize all components
    initMobileMenu();
    initFlashMessages();
    initQuantitySelectors();
    initFormValidation();
    initRatingSystem();
    
    // Update cart count from server if user is logged in
    updateMiniCartCount();
});

/**
 * Mobile Menu Toggle
 */
function initMobileMenu() {
    const mobileMenuButton = document.getElementById('mobile-menu-button');
    const mobileMenu = document.getElementById('mobile-menu');
    
    if (mobileMenuButton && mobileMenu) {
        mobileMenuButton.addEventListener('click', function() {
            mobileMenu.classList.toggle('hidden');
            mobileMenuButton.innerHTML = mobileMenu.classList.contains('hidden') 
                ? '<i class="fas fa-bars text-2xl"></i>' 
                : '<i class="fas fa-times text-2xl"></i>';
        });
    }
}

/**
 * Auto-dismiss flash messages
 */
function initFlashMessages() {
    const flashMessages = document.querySelectorAll('.flash-message');
    
    flashMessages.forEach(function(message) {
        // Auto dismiss after 5 seconds
        setTimeout(function() {
            message.style.opacity = '0';
            setTimeout(function() {
                message.style.display = 'none';
            }, 300);
        }, 5000);
        
        // Close button
        const closeBtn = message.querySelector('button');
        if (closeBtn) {
            closeBtn.addEventListener('click', function() {
                message.style.opacity = '0';
                setTimeout(function() {
                    message.style.display = 'none';
                }, 300);
            });
        }
    });
}

/**
 * Quantity Selectors
 */
function initQuantitySelectors() {
    const quantitySelectors = document.querySelectorAll('.quantity-selector');
    
    quantitySelectors.forEach(function(selector) {
        const minusBtn = selector.querySelector('.minus-btn');
        const plusBtn = selector.querySelector('.plus-btn');
        const input = selector.querySelector('input');
        
        if (minusBtn && plusBtn && input) {
            minusBtn.addEventListener('click', function() {
                let value = parseInt(input.value);
                if (value > 1) {
                    value--;
                    input.value = value;
                    updateSubtotal(selector);
                }
            });
            
            plusBtn.addEventListener('click', function() {
                let value = parseInt(input.value);
                let max = parseInt(input.getAttribute('max') || '100');
                if (value < max) {
                    value++;
                    input.value = value;
                    updateSubtotal(selector);
                }
            });
            
            input.addEventListener('change', function() {
                let value = parseInt(input.value);
                let min = parseInt(input.getAttribute('min') || '1');
                let max = parseInt(input.getAttribute('max') || '100');
                
                if (isNaN(value) || value < min) {
                    input.value = min;
                } else if (value > max) {
                    input.value = max;
                }
                
                updateSubtotal(selector);
            });
        }
    });
}

/**
 * Update item subtotal
 */
function updateSubtotal(selector) {
    const input = selector.querySelector('input');
    const subtotalEl = selector.closest('.cart-item').querySelector('.subtotal');
    const priceEl = selector.closest('.cart-item').querySelector('.price');
    
    if (input && subtotalEl && priceEl) {
        const quantity = parseInt(input.value);
        const price = parseFloat(priceEl.getAttribute('data-price'));
        const subtotal = (quantity * price).toFixed(2);
        
        subtotalEl.textContent = 'KES ' + subtotal;
        subtotalEl.setAttribute('data-subtotal', subtotal);
        
        // Update cart total
        updateCartTotal();
    }
}

/**
 * Update cart total
 */
function updateCartTotal() {
    const subtotals = document.querySelectorAll('.subtotal');
    const totalEl = document.getElementById('cart-total');
    
    if (subtotals.length > 0 && totalEl) {
        let total = 0;
        
        subtotals.forEach(function(subtotal) {
            total += parseFloat(subtotal.getAttribute('data-subtotal') || 0);
        });
        
        totalEl.textContent = 'KES ' + total.toFixed(2);
    }
}

/**
 * Form validation
 */
function initFormValidation() {
    const forms = document.querySelectorAll('form.needs-validation');
    
    forms.forEach(function(form) {
        form.addEventListener('submit', function(event) {
            if (!form.checkValidity()) {
                event.preventDefault();
                event.stopPropagation();
            }
            
            form.classList.add('was-validated');
        }, false);
    });
}

/**
 * Rating System
 */
function initRatingSystem() {
    const ratingInputs = document.querySelectorAll('.rating-input');
    
    ratingInputs.forEach(function(input) {
        const stars = input.querySelectorAll('.star');
        const ratingValue = input.querySelector('input[type="hidden"]');
        
        stars.forEach(function(star, index) {
            star.addEventListener('click', function() {
                const value = index + 1;
                ratingValue.value = value;
                
                // Update star visuals
                stars.forEach(function(s, i) {
                    s.classList.toggle('text-solar-orange', i < value);
                    s.classList.toggle('text-gray-300', i >= value);
                });
            });
            
            star.addEventListener('mouseover', function() {
                const value = index + 1;
                
                // Update star visuals on hover
                stars.forEach(function(s, i) {
                    s.classList.toggle('text-solar-orange-light', i < value);
                    s.classList.remove('text-gray-300');
                });
            });
            
            star.addEventListener('mouseout', function() {
                const value = parseInt(ratingValue.value) || 0;
                
                // Restore original star visuals
                stars.forEach(function(s, i) {
                    s.classList.toggle('text-solar-orange', i < value);
                    s.classList.toggle('text-gray-300', i >= value);
                    s.classList.remove('text-solar-orange-light');
                });
            });
        });
    });
}

/**
 * Update mini cart count
 */
function updateMiniCartCount() {
    fetch('/api/cart/count')
        .then(response => response.json())
        .then(data => {
            const cartCount = document.getElementById('cart-count');
            const mobileCartCount = document.getElementById('mobile-cart-count');
            
            if (cartCount) {
                cartCount.textContent = data.count;
            }
            
            if (mobileCartCount) {
                mobileCartCount.textContent = data.count;
            }
        })
        .catch(error => console.error('Error updating cart count:', error));
}

/**
 * Show toast notification
 */
function showToast(message, type = 'success') {
    const toast = document.createElement('div');
    toast.className = `fixed bottom-4 right-4 p-4 rounded-lg shadow-lg z-50 ${
        type === 'success' ? 'bg-green-500' :
        type === 'error' ? 'bg-red-500' :
        type === 'warning' ? 'bg-yellow-500' :
        'bg-blue-500'
    } text-white`;
    
    toast.innerHTML = `
        <div class="flex items-center">
            <i class="fas fa-${
                type === 'success' ? 'check-circle' :
                type === 'error' ? 'exclamation-circle' :
                type === 'warning' ? 'exclamation-triangle' :
                'info-circle'
            } mr-3 text-xl"></i>
            <p>${message}</p>
            <button type="button" class="ml-auto text-white hover:text-gray-200" onclick="this.parentElement.parentElement.remove()">
                <i class="fas fa-times"></i>
            </button>
        </div>
    `;
    
    document.body.appendChild(toast);
    
    // Auto remove after 5 seconds
    setTimeout(function() {
        toast.classList.add('opacity-0');
        setTimeout(function() {
            toast.remove();
        }, 300);
    }, 5000);
}
