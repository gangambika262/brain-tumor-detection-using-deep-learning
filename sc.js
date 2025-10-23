document.addEventListener("DOMContentLoaded", () => {
  const loginForm = document.getElementById("loginForm");
  const registerForm = document.getElementById("registerForm");
  const showRegister = document.getElementById("showRegister");
  const showLogin = document.getElementById("showLogin");
  const errorMsg = document.getElementById("errorMsg");
  const logoutBtn = document.getElementById("logoutBtn");

  if (showRegister) {
    showRegister.addEventListener("click", (e) => {
      e.preventDefault();
      loginForm.classList.add("hidden");
      registerForm.classList.remove("hidden");
      errorMsg.innerText = "";
    });
  }

  if (showLogin) {
    showLogin.addEventListener("click", (e) => {
      e.preventDefault();
      registerForm.classList.add("hidden");
      loginForm.classList.remove("hidden");
      errorMsg.innerText = "";
    });
  }

  if (registerForm) {
    registerForm.addEventListener("submit", (e) => {
      e.preventDefault();
      const newUser = document.getElementById("regUser").value.trim();
      const newPass = document.getElementById("regPass").value.trim();

      if (newUser && newPass) {
        localStorage.setItem("username", newUser);
        localStorage.setItem("password", newPass);
        alert("✅ Registration successful! Please login.");
        registerForm.classList.add("hidden");
        loginForm.classList.remove("hidden");
      } else {
        errorMsg.innerText = "⚠️ Please fill all fields.";
      }
    });
  }

  if (loginForm) {
    loginForm.addEventListener("submit", (e) => {
      e.preventDefault();
      const user = document.getElementById("loginUser").value.trim();
      const pass = document.getElementById("loginPass").value.trim();
      const savedUser = localStorage.getItem("username");
      const savedPass = localStorage.getItem("password");

      if (!user || !pass) {
        errorMsg.innerText = "⚠️ Please enter username and password.";
      } else if (user === savedUser && pass === savedPass) {
        window.location.href = "index";
      } else {
        errorMsg.innerText = "❌ Invalid username or password!";
      }
    });
  }

  if (logoutBtn) {
    logoutBtn.addEventListener("click", () => {
      window.location.href = "login";
    });
  }

  const fileInput = document.querySelector("input[type='file']");
  const analyzeForm = document.querySelector(".upload-section form");
  const loader = document.getElementById("loader");
  const resultText = document.getElementById("resultText");
  const preview = document.getElementById("previewImg");

  if (fileInput && analyzeForm) {
    fileInput.addEventListener("change", () => {
      const file = fileInput.files[0];
      if (file) {
        const reader = new FileReader();
        reader.onload = (e) => {
          preview.src = e.target.result;
          preview.style.display = "block";
        };
        reader.readAsDataURL(file);
      }
    });

    analyzeForm.addEventListener("submit", (e) => {
      e.preventDefault();
      const file = fileInput.files[0];
      if (!file) return alert("Please upload an MRI scan.");

      const formData = new FormData();
      formData.append("file", file);

      loader.style.display = "block";
      resultText.textContent = "";

      fetch("/predict", {
        method: "POST",
        body: formData,
      })
        .then((res) => res.text())
        .then((html) => {
          loader.style.display = "none";
          document.body.innerHTML = html;
        })
        .catch((err) => {
          loader.style.display = "none";
          alert("❌ Error predicting tumor. Please try again.");
          console.error(err);
        });
    });
  }
});
