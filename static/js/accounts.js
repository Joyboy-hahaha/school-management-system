function togglePassword(fieldId, button) {
    const passwordField = document.getElementById(fieldId);

    if (passwordField.type === "password") {
        passwordField.type = "text";
        button.textContent = "🙈";
    } else {
        passwordField.type = "password";
        button.textContent = "👁";
    }
}