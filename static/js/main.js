// Main JavaScript file for Solar E-commerce website

document.addEventListener('DOMContentLoaded', function() {
    // Initialize mobile menu toggle
    initMobileMenu();
    
    // Initialize flash message auto-dismiss
    initFlashMessages();
    
    // Initialize product quantity selectors
    initQuantitySelectors();
    
    // Initialize form validation
    initFormValidation();
    
    // Initialize rating system
    initRatingSystem();
});

// Mobile menu toggle functionality
function initMobileMenu() {
    const mobileMenuButton = document.getElementById('mobile-menu-button');
    const mobileMenu = document.getElementById('mobile-menu');
    
    if (mobileMenuButton && mobileMenu) {
        mobileMenuButton.addEventListener('click', function() {
            const isHidden = mobileMenu.classList.contains('hidden');
            
            if (isHidden) {
                mobileMenu.classList.remove('hidden');
                mobileMenuButton.setAttribute('aria-expanded', 'true');
            } else {
                mobileMenu.classList.add('hidden');
                mobileMenuButton.setAttribute('aria-expanded', 'false');
            }
        });
    }
}

// Flash message auto-dismiss
function initFlashMessages() {
    const flashMessages = document.querySelectorAll('.flash-message');
    
    flashMessages.forEach(function(message) {
        // Auto-dismiss flash messages after 5 seconds
        setTimeout(function() {
            message.classList.add('opacity-0');
            setTimeout(function() {
                message.remove();
            }, 300);
        }, 5000);
        
        // Allow manual dismissal
        const dismissButton = message.querySelector('.dismiss-button');
        if (dismissButton) {
            dismissButton.addEventListener('click', function() {
                message.classList.add('opacity-0');
                setTimeout(function() {
                    message.remove();
                }, 300);
            });
        }
    });
}

// Product quantity selectors
function initQuantitySelectors() {
    const quantitySelectors = document.querySelectorAll('.quantity-selector');
    
    quantitySelectors.forEach(function(selector) {
        const decrementButton = selector.querySelector('.decrement');
        const incrementButton = selector.querySelector('.increment');
        const quantityInput = selector.querySelector('input[type="number"]');
        
        if (decrementButton && incrementButton && quantityInput) {
            decrementButton.addEventListener('click', function() {
                const currentValue = parseInt(quantityInput.value, 10);
                if (currentValue > 1) {
                    quantityInput.value = currentValue - 1;
                    quantityInput.dispatchEvent(new Event('change'));
                }
            });
            
            incrementButton.addEventListener('click', function() {
                const currentValue = parseInt(quantityInput.value, 10);
                const maxValue = parseInt(quantityInput.getAttribute('max'), 10) || 99;
                
                if (currentValue < maxValue) {
                    quantityInput.value = currentValue + 1;
                    quantityInput.dispatchEvent(new Event('change'));
                }
            });
            
            // Ensure input doesn't go below min or above max
            quantityInput.addEventListener('change', function() {
                let value = parseInt(quantityInput.value, 10);
                const minValue = parseInt(quantityInput.getAttribute('min'), 10) || 1;
                const maxValue = parseInt(quantityInput.getAttribute('max'), 10) || 99;
                
                if (isNaN(value) || value < minValue) {
                    value = minValue;
                } else if (value > maxValue) {
                    value = maxValue;
                }
                
                quantityInput.value = value;
                
                // Update subtotal if on cart page
                updateSubtotal(selector);
            });
        }
    });
}

// Update subtotal when quantity changes on cart page
function updateSubtotal(selector) {
    const row = selector.closest('.cart-item');
    if (row) {
        const quantityInput = selector.querySelector('input[type="number"]');
        const unitPriceElement = row.querySelector('.unit-price');
        const subtotalElement = row.querySelector('.subtotal');
        
        if (quantityInput && unitPriceElement && subtotalElement) {
            const quantity = parseInt(quantityInput.value, 10);
            const unitPrice = parseFloat(unitPriceElement.getAttribute('data-price'));
            const subtotal = (quantity * unitPrice).toFixed(2);
            
            subtotalElement.textContent = `$${subtotal}`;
            subtotalElement.setAttribute('data-subtotal', subtotal);
            
            // Update cart total
            updateCartTotal();
        }
    }
}

// Update cart total
function updateCartTotal() {
    const subtotalElements = document.querySelectorAll('.subtotal');
    const totalElement = document.getElementById('cart-total');
    
    if (subtotalElements.length > 0 && totalElement) {
        let total = 0;
        
        subtotalElements.forEach(function(element) {
            total += parseFloat(element.getAttribute('data-subtotal'));
        });
        
        totalElement.textContent = `$${total.toFixed(2)}`;
    }
}

// Form validation
function initFormValidation() {
    const forms = document.querySelectorAll('form[data-validate="true"]');
    
    forms.forEach(function(form) {
        form.addEventListener('submit', function(event) {
            const requiredFields = form.querySelectorAll('[required]');
            let isValid = true;
            
            requiredFields.forEach(function(field) {
                const errorMessage = field.getAttribute('data-error-message') || 'This field is required';
                const errorElement = document.getElementById(`${field.id}-error`);
                
                // Clear previous errors
                field.classList.remove('border-red-500');
                if (errorElement) {
                    errorElement.textContent = '';
                    errorElement.classList.add('hidden');
                }
                
                // Validate based on field type
                if (field.type === 'email') {
                    // Simple email validation regex
                    const emailPattern = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
                    if (!field.value.match(emailPattern)) {
                        isValid = false;
                        field.classList.add('border-red-500');
                        if (errorElement) {
                            errorElement.textContent = 'Please enter a valid email address';
                            errorElement.classList.remove('hidden');
                        }
                    }
                } else if (field.value.trim() === '') {
                    isValid = false;
                    field.classList.add('border-red-500');
                    if (errorElement) {
                        errorElement.textContent = errorMessage;
                        errorElement.classList.remove('hidden');
                    }
                }
            });
            
            if (!isValid) {
                event.preventDefault();
            }
        });
    });
}

// Initialize star rating system
function initRatingSystem() {
    const ratingContainers = document.querySelectorAll('.rating-input');
    
    ratingContainers.forEach(function(container) {
        const stars = container.querySelectorAll('.star');
        const ratingInput = container.querySelector('input[type="hidden"]');
        
        stars.forEach(function(star, index) {
            star.addEventListener('click', function() {
                const rating = index + 1;
                
                // Update visual stars
                stars.forEach(function(s, i) {
                    if (i < rating) {
                        s.classList.add('text-yellow-500');
                        s.classList.remove('text-gray-300');
                    } else {
                        s.classList.remove('text-yellow-500');
                        s.classList.add('text-gray-300');
                    }
                });
                
                // Update hidden input value
                if (ratingInput) {
                    ratingInput.value = rating;
                }
            });
            
            // Hover effects
            star.addEventListener('mouseenter', function() {
                const currentRating = parseInt(ratingInput.value) || 0;
                
                stars.forEach(function(s, i) {
                    if (i <= index) {
                        s.classList.add('text-yellow-400');
                        s.classList.remove('text-gray-300');
                        s.classList.remove('text-yellow-500');
                    } else {
                        s.classList.remove('text-yellow-400');
                        s.classList.remove('text-yellow-500');
                        s.classList.add('text-gray-300');
                    }
                });
            });
            
            container.addEventListener('mouseleave', function() {
                const currentRating = parseInt(ratingInput.value) || 0;
                
                stars.forEach(function(s, i) {
                    if (i < currentRating) {
                        s.classList.add('text-yellow-500');
                        s.classList.remove('text-yellow-400');
                        s.classList.remove('text-gray-300');
                    } else {
                        s.classList.remove('text-yellow-500');
                        s.classList.remove('text-yellow-400');
                        s.classList.add('text-gray-300');
                    }
                });
            });
        });
    });
}

// Create a toast notification
function showToast(message, type = 'success') {
    const toast = document.createElement('div');
    toast.className = `toast toast-${type} fade-in`;
    toast.innerHTML = `
        <div class="flex justify-between items-center">
            <div>${message}</div>
            <button type="button" class="ml-4 text-white" onclick="this.parentNode.parentNode.remove()">
                <svg class="w-4 h-4" fill="currentColor" viewBox="0 0 20 20">
                    <path fill-rule="evenodd" d="M4.293 4.293a1 1 0 011.414 0L10 8.586l4.293-4.293a1 1 0 111.414 1.414L11.414 10l4.293 4.293a1 1 0 01-1.414 1.414L10 11.414l-4.293 4.293a1 1 0 01-1.414-1.414L8.586 10 4.293 5.707a1 1 0 010-1.414z" clip-rule="evenodd"></path>
                </svg>
            </button>
        </div>
    `;
    
    document.body.appendChild(toast);
    
    // Auto-remove after 3 seconds
    setTimeout(() => {
        toast.classList.add('fade-out');
        setTimeout(() => {
            toast.remove();
        }, 500);
    }, 3000);
}
