const loginForm = document.getElementById("login-form");
const loginResponse = document.getElementById("login-response");
const coursesResponse = document.getElementById("courses-response");
const fetchButton = document.getElementById("fetch-courses");
let token = "";

const formatJSON = (data) => JSON.stringify(data, null, 2);

loginForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  loginResponse.textContent = "Mengirim permintaan...";
  const payload = {
    username: loginForm.username.value,
    password: loginForm.password.value,
  };

  try {
    const res = await fetch("/api/login", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    const data = await res.json();
    loginResponse.textContent = formatJSON(data);
    if (res.ok && data.access_token) {
      token = data.access_token;
      fetchButton.disabled = false;
    } else {
      fetchButton.disabled = true;
      token = "";
    }
  } catch (err) {
    loginResponse.textContent = `Terjadi kesalahan: ${err.message}`;
    fetchButton.disabled = true;
    token = "";
  }
});

fetchButton.addEventListener("click", async () => {
  if (!token) {
    coursesResponse.textContent = "Token belum tersedia.";
    return;
  }
  coursesResponse.textContent = "Mengambil data...";
  try {
    const res = await fetch("/api/courses", {
      headers: { Authorization: `Bearer ${token}` },
    });
    const data = await res.json();
    coursesResponse.textContent = formatJSON(data);
  } catch (err) {
    coursesResponse.textContent = `Terjadi kesalahan: ${err.message}`;
  }
});
