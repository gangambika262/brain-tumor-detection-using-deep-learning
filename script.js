document.addEventListener("DOMContentLoaded", () => {
  // Element selectors
  const loginForm = document.getElementById("loginForm");
  const registerForm = document.getElementById("registerForm");
  const showRegister = document.getElementById("showRegister");
  const showLogin = document.getElementById("showLogin");
  const errorMsg = document.getElementById("errorMsg");
  const logoutBtn = document.getElementById("logoutBtn");

  const fileInput = document.querySelector("input[type='file']");
  const analyzeForm = document.querySelector(".upload-section form");
  const loader = document.getElementById("loader");
  const resultText = document.getElementById("resultText");
  const resultImg = document.getElementById("resultImg");
  const previewImg = document.getElementById("previewImg");

  // Utility Functions
  const clearError = () => (errorMsg.innerText = "");
  const toggleForms = (showLoginForm) => {
    loginForm.classList.toggle("hidden", !showLoginForm);
    registerForm.classList.toggle("hidden", showLoginForm);
    clearError();
  };



  // Switch Forms
  showRegister?.addEventListener("click", (e) => {
    e.preventDefault();
    toggleForms(false);
  });

  showLogin?.addEventListener("click", (e) => {
    e.preventDefault();
    toggleForms(true);
  });

  // Registration Logic
  registerForm?.addEventListener("submit", (e) => {
    e.preventDefault();
    const username = document.getElementById("regUser").value.trim();
    const password = document.getElementById("regPass").value.trim();

    if (!username || !password) {
      errorMsg.innerText = "⚠️ Please fill all fields.";
      return;
    }

    localStorage.setItem("username", username);
    localStorage.setItem("password", password);

    alert("✅ Registration successful! Please login.");
    toggleForms(true);
  });

  // Login Logic
  loginForm?.addEventListener("submit", (e) => {
    e.preventDefault();
    const username = document.getElementById("loginUser").value.trim();
    const password = document.getElementById("loginPass").value.trim();
    const savedUsername = localStorage.getItem("username");
    const savedPassword = localStorage.getItem("password");

    if (!username || !password) {
      errorMsg.innerText = "⚠️ Please enter username and password.";
    } else if (username === savedUsername && password === savedPassword) {
      window.location.href = "index.html";
    } else {
      errorMsg.innerText = "❌ Invalid username or password!";
    }
  });

  // Logout
  logoutBtn?.addEventListener("click", () => {
    window.location.href = "login.html";
  });

  // Preview MRI Image
  fileInput?.addEventListener("change", () => {
    const file = fileInput.files[0];
    if (!file) return;

    const reader = new FileReader();
    reader.onload = (e) => {
      previewImg.src = e.target.result;
      previewImg.style.display = "block";
    };
    reader.readAsDataURL(file);
  });

  // Tumor Detection Form Submission
  analyzeForm?.addEventListener("submit", (e) => {
    e.preventDefault();
    const file = fileInput.files[0];
    if (!file) return alert("⚠️ Please upload an MRI scan.");

    const formData = new FormData();
    formData.append("file", file);

    loader.style.display = "block";
    resultText.textContent = "";
    if (resultImg) resultImg.style.display = "none";

    fetch("/predict", {
      method: "POST",
      body: formData,
    })
      .then((res) => res.text())
      .then((html) => {
        loader.style.display = "none";
        document.body.innerHTML = html; // Replace page with prediction result
      })
      .catch((err) => {
        loader.style.display = "none";
        alert("❌ Error predicting tumor. Please try again.");
        console.error("Prediction error:", err);
      });
  });
});
