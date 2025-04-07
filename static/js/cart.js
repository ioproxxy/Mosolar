// Cart functionality for Solar E-commerce website

document.addEventListener('DOMContentLoaded', function() {
    initCartFunctionality();
});

function initCartFunctionality() {
    // Handle quantity selectors
    const quantitySelectors = document.querySelectorAll('.quantity-selector');

    quantitySelectors.forEach(function(selector) {
        const decrementBtn = selector.querySelector('.decrement');
        const incrementBtn = selector.querySelector('.increment');
        const input = selector.querySelector('input[name="quantity"]');
        const form = selector.closest('.update-cart-form');

        if (decrementBtn && incrementBtn && input && form) {
            decrementBtn.addEventListener('click', function() {
                const currentValue = parseInt(input.value);
                if (currentValue > 1) {
                    input.value = currentValue - 1;
                    updateCartItemQuantity(form);
                }
            });

            incrementBtn.addEventListener('click', function() {
                const currentValue = parseInt(input.value);
                const maxValue = parseInt(input.getAttribute('max')) || 100;
                if (currentValue < maxValue) {
                    input.value = currentValue + 1;
                    updateCartItemQuantity(form);
                }
            });

            input.addEventListener('change', function() {
                updateCartItemQuantity(form);
            });
        }
    });

    // Handle remove from cart buttons
    const removeButtons = document.querySelectorAll('.remove-from-cart-btn');
    removeButtons.forEach(function(button) {
        button.addEventListener('click', function(event) {
            event.preventDefault();
            const itemId = this.getAttribute('data-item-id');
            removeCartItem(itemId, button);
        });
    });
}

function updateCartItemQuantity(form) {
    const formData = new FormData(form);
    const cartItem = form.closest('.cart-item');

    // Show loading state
    if (cartItem) {
        cartItem.style.opacity = '0.5';
    }

    fetch('/cart/update', {
        method: 'POST',
        body: formData,
        credentials: 'same-origin'
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            // Update item subtotal
            const subtotalElement = cartItem.querySelector('.subtotal');
            if (subtotalElement) {
                subtotalElement.textContent = `KSh ${data.subtotal.toFixed(2)}`;
                subtotalElement.setAttribute('data-subtotal', data.subtotal);
            }

            // Update cart total
            const cartTotalElement = document.getElementById('cart-total');
            const orderTotalElement = document.getElementById('order-total');
            if (cartTotalElement) {
                cartTotalElement.textContent = `KSh ${data.total.toFixed(2)}`;
            }
            if (orderTotalElement) {
                orderTotalElement.textContent = `KSh ${data.total.toFixed(2)}`;
            }
        } else {
            // Show error message
            alert(data.message || 'Failed to update cart');
            // Reset quantity input to previous value
            const input = form.querySelector('input[name="quantity"]');
            if (input) {
                input.value = input.defaultValue;
            }
        }
    })
    .catch(error => {
        console.error('Error updating cart:', error);
        alert('Failed to update cart');
    })
    .finally(() => {
        // Remove loading state
        if (cartItem) {
            cartItem.style.opacity = '1';
        }
    });
}

function removeCartItem(itemId, button) {
    const cartItem = button.closest('.cart-item');
    if (!cartItem) return;

    // Show loading state
    cartItem.style.opacity = '0.5';

    fetch(`/cart/remove/${itemId}`, {
        method: 'POST',
        credentials: 'same-origin'
    })
    .then(response => {
        if (!response.ok) throw new Error('Failed to remove item');
        return response.text();
    })
    .then(() => {
        // Remove item with animation
        cartItem.style.opacity = '0';
        setTimeout(() => {
            cartItem.remove();

            // Recalculate cart total
            updateCartTotal();

            // Check if cart is empty
            const remainingItems = document.querySelectorAll('.cart-item');
            if (remainingItems.length === 0) {
                location.reload(); // Reload to show empty cart state
            }
        }, 300);
    })
    .catch(error => {
        console.error('Error removing item:', error);
        alert('Failed to remove item from cart');
        cartItem.style.opacity = '1';
    });
}

function updateCartTotal() {
    const subtotalElements = document.querySelectorAll('.subtotal');
    let total = 0;

    subtotalElements.forEach(element => {
        const subtotal = parseFloat(element.getAttribute('data-subtotal') || 0);
        total += subtotal;
    });

    // Update total displays
    const cartTotalElement = document.getElementById('cart-total');
    const orderTotalElement = document.getElementById('order-total');

    if (cartTotalElement) {
        cartTotalElement.textContent = `KSh ${total.toFixed(2)}`;
    }
    if (orderTotalElement) {
        orderTotalElement.textContent = `KSh ${total.toFixed(2)}`;
    }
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