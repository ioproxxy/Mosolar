/**
 * Mo Solar Technologies - Main JavaScript
 */
document.addEventListener('DOMContentLoaded', function() {
    // Initialize all components
    initMobileMenu();
    initFlashMessages();
    initQuantitySelectors();
    initFormValidation();
    initRatingSystem();
    initProductFilters();
    initAnimations();
    
    // Update cart count from server if available
    updateCartCount();
});

/**
 * Mobile Menu Toggle
 */
function initMobileMenu() {
    const mobileMenuToggle = document.getElementById('mobile-menu-toggle');
    const mobileMenu = document.getElementById('mobile-menu');
    
    if (mobileMenuToggle && mobileMenu) {
        mobileMenuToggle.addEventListener('click', function() {
            mobileMenu.classList.toggle('hidden');
            const isOpen = !mobileMenu.classList.contains('hidden');
            mobileMenuToggle.innerHTML = isOpen ? 
                '<i class="fas fa-times text-2xl"></i>' : 
                '<i class="fas fa-bars text-2xl"></i>';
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
                message.remove();
            }, 300);
        }, 5000);
        
        // Close button
        const closeBtn = message.querySelector('button');
        if (closeBtn) {
            closeBtn.addEventListener('click', function() {
                message.style.opacity = '0';
                setTimeout(function() {
                    message.remove();
                }, 300);
            });
        }
    });
}

/**
 * Quantity Selectors (for products and cart)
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
 * Update item subtotal in cart
 */
function updateSubtotal(selector) {
    const cartItem = selector.closest('.cart-item');
    if (!cartItem) return;
    
    const input = selector.querySelector('input');
    const subtotalEl = cartItem.querySelector('.subtotal');
    const priceEl = cartItem.querySelector('.price');
    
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
    
    // Special handling for checkout form - force submission
    const checkoutForm = document.getElementById('checkout-form');
    if (checkoutForm) {
        // Remove any existing event listeners that might prevent submission
        const newForm = checkoutForm.cloneNode(true);
        checkoutForm.parentNode.replaceChild(newForm, checkoutForm);
        
        // Add minimal validation only
        newForm.addEventListener('submit', function(event) {
            console.log('Checkout form submitting...'); // Debug
            
            // Basic required field validation
            const requiredFields = newForm.querySelectorAll('[required]');
            let allValid = true;
            
            requiredFields.forEach(field => {
                if (!field.value.trim()) {
                    field.style.borderColor = 'red';
                    allValid = false;
                } else {
                    field.style.borderColor = '';
                }
            });
            
            if (!allValid) {
                event.preventDefault();
                alert('Please fill in all required fields.');
                return false;
            }
            
            // Check if a payment method is selected
            const paymentMethod = newForm.querySelector('input[name="payment_method_id"]:checked');
            if (!paymentMethod) {
                event.preventDefault();
                alert('Please select a payment method.');
                return false;
            }
            
            console.log('Form validation passed, submitting...');
            return true;
        });
    }
    
    // Password strength meter
    const passwordInputs = document.querySelectorAll('input[type="password"][data-password-strength]');
    
    passwordInputs.forEach(function(input) {
        const strengthMeter = document.createElement('div');
        strengthMeter.className = 'password-strength-meter mt-1 h-1 rounded-full overflow-hidden bg-gray-200';
        
        const strengthBar = document.createElement('div');
        strengthBar.className = 'h-full transition-all duration-300';
        strengthMeter.appendChild(strengthBar);
        
        input.parentNode.insertBefore(strengthMeter, input.nextSibling);
        
        input.addEventListener('input', function() {
            const strength = calculatePasswordStrength(input.value);
            let color;
            
            if (strength < 25) {
                color = 'bg-red-500';
                strengthBar.style.width = '25%';
            } else if (strength < 50) {
                color = 'bg-orange-500';
                strengthBar.style.width = '50%';
            } else if (strength < 75) {
                color = 'bg-yellow-500';
                strengthBar.style.width = '75%';
            } else {
                color = 'bg-green-500';
                strengthBar.style.width = '100%';
            }
            
            strengthBar.className = 'h-full ' + color;
        });
    });
}

/**
 * Calculate password strength (simple example)
 */
function calculatePasswordStrength(password) {
    let strength = 0;
    
    if (password.length >= 8) strength += 25;
    if (password.match(/[a-z]/) && password.match(/[A-Z]/)) strength += 25;
    if (password.match(/\d/)) strength += 25;
    if (password.match(/[^a-zA-Z\d]/)) strength += 25;
    
    return strength;
}

/**
 * Rating System for product reviews
 */
function initRatingSystem() {
    const ratingContainers = document.querySelectorAll('.rating-container');
    
    ratingContainers.forEach(function(container) {
        const stars = container.querySelectorAll('.star');
        const ratingInput = container.querySelector('input[type="hidden"]');
        
        if (stars.length && ratingInput) {
            stars.forEach(function(star, index) {
                // Click to select rating
                star.addEventListener('click', function() {
                    const rating = index + 1;
                    ratingInput.value = rating;
                    
                    // Update star styling
                    stars.forEach(function(s, i) {
                        s.classList.toggle('text-solar-orange', i < rating);
                        s.classList.toggle('text-gray-300', i >= rating);
                    });
                });
                
                // Hover effects
                star.addEventListener('mouseenter', function() {
                    const rating = index + 1;
                    
                    stars.forEach(function(s, i) {
                        if (i < rating) {
                            s.classList.add('text-solar-orange-light');
                            s.classList.remove('text-gray-300', 'text-solar-orange');
                        }
                    });
                });
                
                star.addEventListener('mouseleave', function() {
                    const currentRating = parseInt(ratingInput.value) || 0;
                    
                    stars.forEach(function(s, i) {
                        s.classList.remove('text-solar-orange-light');
                        s.classList.toggle('text-solar-orange', i < currentRating);
                        s.classList.toggle('text-gray-300', i >= currentRating);
                    });
                });
            });
        }
    });
}

/**
 * Product Filters for product listing
 */
function initProductFilters() {
    const categorySelect = document.getElementById('category-filter');
    const priceRangeMin = document.getElementById('price-min');
    const priceRangeMax = document.getElementById('price-max');
    const sortSelect = document.getElementById('sort-by');
    const filterForm = document.getElementById('filter-form');
    
    if (filterForm) {
        // Update form when filters change
        const filterInputs = [categorySelect, priceRangeMin, priceRangeMax, sortSelect];
        
        filterInputs.forEach(function(input) {
            if (input) {
                input.addEventListener('change', function() {
                    filterForm.submit();
                });
            }
        });
    }
}

/**
 * Animation effects for UI elements
 */
function initAnimations() {
    // Animate elements when they come into view
    const animateElements = document.querySelectorAll('.animate-on-scroll');
    
    if (animateElements.length) {
        // Simple animation observer
        const observer = new IntersectionObserver((entries) => {
            entries.forEach(entry => {
                if (entry.isIntersecting) {
                    entry.target.classList.add('animated');
                    // Stop observing after animation is applied
                    observer.unobserve(entry.target);
                }
            });
        }, { threshold: 0.1 });
        
        animateElements.forEach(element => {
            observer.observe(element);
        });
    }
    
    // Add hover effects for product cards
    const productCards = document.querySelectorAll('.product-card');
    
    productCards.forEach(function(card) {
        card.addEventListener('mouseenter', function() {
            const button = card.querySelector('.add-to-cart-btn');
            if (button) {
                button.classList.remove('opacity-0');
                button.classList.add('opacity-100');
            }
        });
        
        card.addEventListener('mouseleave', function() {
            const button = card.querySelector('.add-to-cart-btn');
            if (button) {
                button.classList.remove('opacity-100');
                button.classList.add('opacity-0');
            }
        });
    });
}

/**
 * Update cart count in the header
 */
function updateCartCount() {
    fetch('/api/cart/count')
        .then(response => response.json())
        .then(data => {
            if (data.count !== undefined) {
                const cartCountBadges = document.querySelectorAll('#cart-count, #mobile-cart-count');
                cartCountBadges.forEach(badge => {
                    badge.textContent = data.count;
                    
                    // Animate if count increased
                    badge.classList.add('scale-110');
                    setTimeout(() => {
                        badge.classList.remove('scale-110');
                    }, 300);
                });
            }
        })
        .catch(error => {
            console.error('Error updating cart count:', error);
        });
}

/**
 * Add to cart animation
 */
function addToCartAnimation(button) {
    // Create a clone of the button to animate
    const btnRect = button.getBoundingClientRect();
    const cart = document.querySelector('#cart-count');
    
    if (!cart) return;
    
    const cartRect = cart.getBoundingClientRect();
    
    // Create flying dot
    const dot = document.createElement('div');
    dot.className = 'fixed bg-solar-orange rounded-full w-4 h-4 z-50';
    dot.style.top = `${btnRect.top + btnRect.height/2}px`;
    dot.style.left = `${btnRect.left + btnRect.width/2}px`;
    
    document.body.appendChild(dot);
    
    // Animate
    dot.animate([
        { 
            top: `${btnRect.top + btnRect.height/2}px`,
            left: `${btnRect.left + btnRect.width/2}px`,
            opacity: 1,
            transform: 'scale(1)'
        },
        { 
            top: `${cartRect.top + cartRect.height/2}px`,
            left: `${cartRect.left + cartRect.width/2}px`,
            opacity: 0,
            transform: 'scale(0.5)'
        }
    ], {
        duration: 800,
        easing: 'ease-in-out'
    }).onfinish = function() {
        dot.remove();
        
        // Animate cart counter
        cart.classList.add('scale-150', 'bg-solar-orange-light');
        setTimeout(() => {
            cart.classList.remove('scale-150', 'bg-solar-orange-light');
        }, 300);
    };
}

/**
 * Show toast notification
 */
function showToast(message, type = 'success') {
    const toast = document.createElement('div');
    toast.className = `fixed bottom-4 right-4 p-4 rounded-lg shadow-lg z-50 transform translate-y-10 opacity-0 transition-all duration-300 ${
        type === 'success' ? 'bg-solar-green text-white' :
        type === 'error' ? 'bg-red-500 text-white' :
        type === 'warning' ? 'bg-solar-orange text-solar-black' :
        'bg-blue-500 text-white'
    }`;
    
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
    
    // Animate in
    setTimeout(() => {
        toast.classList.remove('translate-y-10', 'opacity-0');
    }, 10);
    
    // Auto remove after 5 seconds
    setTimeout(() => {
        toast.classList.add('translate-y-10', 'opacity-0');
        setTimeout(() => {
            toast.remove();
        }, 300);
    }, 5000);
    
    return toast;
}

// Make helper functions globally accessible
window.addToCartAnimation = addToCartAnimation;
window.showToast = showToast;
