// Cart functionality for Solar E-commerce website

document.addEventListener('DOMContentLoaded', function() {
    // Initialize cart functionality
    initCartFunctionality();
});

function initCartFunctionality() {
    // Handle add to cart buttons
    const addToCartForms = document.querySelectorAll('.add-to-cart-form');
    
    addToCartForms.forEach(function(form) {
        form.addEventListener('submit', function(event) {
            event.preventDefault();
            
            const productId = form.querySelector('input[name="product_id"]').value;
            const quantityInput = form.querySelector('input[name="quantity"]');
            const quantity = quantityInput ? parseInt(quantityInput.value, 10) : 1;
            
            addToCart(productId, quantity, form);
        });
    });
    
    // Handle quantity update in cart
    const updateCartForms = document.querySelectorAll('.update-cart-form');
    
    updateCartForms.forEach(function(form) {
        form.addEventListener('submit', function(event) {
            event.preventDefault();
            
            const itemId = form.querySelector('input[name="item_id"]').value;
            const quantity = parseInt(form.querySelector('input[name="quantity"]').value, 10);
            
            updateCartItem(itemId, quantity, form);
        });
        
        // Auto-update on quantity change
        const quantityInput = form.querySelector('input[name="quantity"]');
        if (quantityInput) {
            quantityInput.addEventListener('change', function() {
                setTimeout(() => {
                    form.dispatchEvent(new Event('submit'));
                }, 300);
            });
        }
    });
    
    // Handle remove from cart buttons
    const removeFromCartButtons = document.querySelectorAll('.remove-from-cart-btn');
    
    removeFromCartButtons.forEach(function(button) {
        button.addEventListener('click', function(event) {
            event.preventDefault();
            
            const itemId = this.getAttribute('data-item-id');
            removeFromCart(itemId, button);
        });
    });
}

// Add product to cart
function addToCart(productId, quantity, form) {
    // Show loading state
    const submitButton = form.querySelector('button[type="submit"]');
    const originalButtonText = submitButton.innerHTML;
    submitButton.disabled = true;
    submitButton.innerHTML = '<span class="inline-block w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin mr-2"></span> Adding...';
    
    // Create form data for the request
    const formData = new FormData();
    formData.append('product_id', productId);
    formData.append('quantity', quantity);
    
    // Send AJAX request to add to cart
    fetch('/cart/add', {
        method: 'POST',
        body: formData,
        credentials: 'same-origin'
    })
    .then(response => {
        if (!response.ok) {
            throw new Error('Failed to add to cart');
        }
        return response.text();
    })
    .then(html => {
        // Show success message
        showToast('Product added to cart successfully', 'success');
        
        // Update mini cart count
        updateMiniCartCount();
        
        // Reset button
        submitButton.disabled = false;
        submitButton.innerHTML = originalButtonText;
    })
    .catch(error => {
        console.error('Error adding to cart:', error);
        showToast('Failed to add product to cart', 'error');
        
        // Reset button
        submitButton.disabled = false;
        submitButton.innerHTML = originalButtonText;
    });
}

// Update cart item quantity
function updateCartItem(itemId, quantity, form) {
    // Show loading state
    const cartItem = form.closest('.cart-item');
    cartItem.classList.add('opacity-50');
    
    // Create form data for the request
    const formData = new FormData();
    formData.append('item_id', itemId);
    formData.append('quantity', quantity);
    
    // Send AJAX request to update cart
    fetch('/cart/update', {
        method: 'POST',
        body: formData,
        credentials: 'same-origin'
    })
    .then(response => {
        if (!response.ok) {
            throw new Error('Failed to update cart');
        }
        return response.text();
    })
    .then(html => {
        // Remove loading state
        cartItem.classList.remove('opacity-50');
        
        // Update subtotal on page without reload
        updateCartSubtotals();
    })
    .catch(error => {
        console.error('Error updating cart:', error);
        showToast('Failed to update cart', 'error');
        
        // Remove loading state
        cartItem.classList.remove('opacity-50');
    });
}

// Remove item from cart
function removeFromCart(itemId, button) {
    // Show loading state
    const cartItem = button.closest('.cart-item');
    cartItem.classList.add('opacity-50');
    
    // Create form data for the request
    const formData = new FormData();
    formData.append('item_id', itemId);
    
    // Send AJAX request to remove from cart
    fetch(`/cart/remove/${itemId}`, {
        method: 'POST',
        credentials: 'same-origin'
    })
    .then(response => {
        if (!response.ok) {
            throw new Error('Failed to remove from cart');
        }
        return response.text();
    })
    .then(html => {
        // Remove the item from the page with animation
        cartItem.classList.add('fade-out');
        setTimeout(() => {
            cartItem.remove();
            
            // Update cart totals
            updateCartSubtotals();
            
            // Update mini cart count
            updateMiniCartCount();
            
            // Show empty cart message if no items left
            const remainingItems = document.querySelectorAll('.cart-item');
            if (remainingItems.length === 0) {
                const cartContainer = document.querySelector('.cart-items-container');
                const emptyCartMessage = document.createElement('div');
                emptyCartMessage.className = 'text-center py-8';
                emptyCartMessage.innerHTML = `
                    <p class="text-gray-500 mb-4">Your cart is empty</p>
                    <a href="/products" class="btn-primary">Continue Shopping</a>
                `;
                cartContainer.appendChild(emptyCartMessage);
            }
            
            showToast('Item removed from cart', 'success');
        }, 300);
    })
    .catch(error => {
        console.error('Error removing from cart:', error);
        showToast('Failed to remove item from cart', 'error');
        
        // Remove loading state
        cartItem.classList.remove('opacity-50');
    });
}

// Update cart subtotals and total
function updateCartSubtotals() {
    const subtotalElements = document.querySelectorAll('.subtotal');
    let total = 0;
    
    subtotalElements.forEach(element => {
        const subtotal = parseFloat(element.getAttribute('data-subtotal'));
        total += subtotal;
    });
    
    const cartTotalElement = document.getElementById('cart-total');
    if (cartTotalElement) {
        cartTotalElement.textContent = `$${total.toFixed(2)}`;
    }
}

// Update mini cart count in header
function updateMiniCartCount() {
    const miniCartCount = document.getElementById('mini-cart-count');
    
    if (miniCartCount) {
        fetch('/cart', {
            method: 'GET',
            credentials: 'same-origin',
            headers: {
                'X-Requested-With': 'XMLHttpRequest'
            }
        })
        .then(response => response.text())
        .then(html => {
            // Create a temporary element to parse the HTML
            const tempDiv = document.createElement('div');
            tempDiv.innerHTML = html;
            
            // Count the cart items
            const cartItems = tempDiv.querySelectorAll('.cart-item');
            const count = cartItems.length;
            
            // Update the count display
            miniCartCount.textContent = count;
            
            if (count > 0) {
                miniCartCount.classList.remove('hidden');
            } else {
                miniCartCount.classList.add('hidden');
            }
        })
        .catch(error => {
            console.error('Error fetching cart count:', error);
        });
    }
}
