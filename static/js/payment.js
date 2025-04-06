// Payment functionality for Solar E-commerce website

document.addEventListener('DOMContentLoaded', function() {
    // Initialize payment method selection
    initPaymentMethodSelection();
    
    // Initialize M-Pesa payment form
    initMpesaPaymentForm();
    
    // Initialize Airtel Money payment form
    initAirtelPaymentForm();
});

function initPaymentMethodSelection() {
    const paymentMethodInputs = document.querySelectorAll('input[name="payment_method_id"]');
    
    paymentMethodInputs.forEach(function(input) {
        input.addEventListener('change', function() {
            // Get selected payment method
            const selectedMethod = this.value;
            
            // Show correct payment method details
            const paymentDetails = document.querySelectorAll('.payment-method-details');
            paymentDetails.forEach(function(detail) {
                detail.classList.add('hidden');
            });
            
            const selectedDetail = document.getElementById(`payment-details-${selectedMethod}`);
            if (selectedDetail) {
                selectedDetail.classList.remove('hidden');
            }
        });
    });
    
    // Trigger change event on the checked input to show correct details initially
    const checkedInput = document.querySelector('input[name="payment_method_id"]:checked');
    if (checkedInput) {
        checkedInput.dispatchEvent(new Event('change'));
    }
}

function initMpesaPaymentForm() {
    const mpesaForm = document.getElementById('mpesa-payment-form');
    
    if (mpesaForm) {
        mpesaForm.addEventListener('submit', function(event) {
            // Prevent default form submission
            event.preventDefault();
            
            // Get phone number
            const phoneInput = mpesaForm.querySelector('input[name="phone_number"]');
            const phoneNumber = phoneInput.value.trim();
            
            // Validate phone number
            if (!validatePhoneNumber(phoneNumber)) {
                showValidationError(phoneInput, 'Please enter a valid phone number');
                return;
            }
            
            // Show loading state
            const submitButton = mpesaForm.querySelector('button[type="submit"]');
            const originalButtonText = submitButton.innerHTML;
            submitButton.disabled = true;
            submitButton.innerHTML = '<span class="inline-block w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin mr-2"></span> Processing...';
            
            // Submit the form
            mpesaForm.submit();
        });
    }
}

function initAirtelPaymentForm() {
    const airtelForm = document.getElementById('airtel-payment-form');
    
    if (airtelForm) {
        airtelForm.addEventListener('submit', function(event) {
            // Prevent default form submission
            event.preventDefault();
            
            // Get phone number
            const phoneInput = airtelForm.querySelector('input[name="phone_number"]');
            const phoneNumber = phoneInput.value.trim();
            
            // Validate phone number
            if (!validatePhoneNumber(phoneNumber)) {
                showValidationError(phoneInput, 'Please enter a valid phone number');
                return;
            }
            
            // Show loading state
            const submitButton = airtelForm.querySelector('button[type="submit"]');
            const originalButtonText = submitButton.innerHTML;
            submitButton.disabled = true;
            submitButton.innerHTML = '<span class="inline-block w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin mr-2"></span> Processing...';
            
            // Submit the form
            airtelForm.submit();
        });
    }
}

function validatePhoneNumber(phoneNumber) {
    // Basic validation - can be enhanced for specific country formats
    return /^[+]?[\d]{10,15}$/.test(phoneNumber);
}

function showValidationError(inputElement, message) {
    // Add error styling
    inputElement.classList.add('border-red-500');
    
    // Create or update error message
    let errorElement = document.getElementById(`${inputElement.name}-error`);
    
    if (!errorElement) {
        errorElement = document.createElement('p');
        errorElement.id = `${inputElement.name}-error`;
        errorElement.className = 'text-red-500 text-sm mt-1';
        inputElement.parentNode.appendChild(errorElement);
    }
    
    errorElement.textContent = message;
    
    // Focus the input
    inputElement.focus();
}
